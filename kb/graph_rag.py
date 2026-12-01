"""Part 6 — GraphRAG: answer by walking the knowledge graph, not by ranking chunks.

    seeds     entities/symbols named in the question  +  pages BM25 likes best
    expand    breadth-first walk up to `hops`, skipping structural edges and hub nodes
    textualize  typed facts  "head -[REL]-> tail  (source; evidence)"  + best chunk per reached page

Global/community summaries (Edge et al., 2024) are a stretch goal; this is the *local* variant.

    python -m kb.graph_rag "Can I use the 3D view together with map mode?"
    python -m kb.graph_rag --related "map mode"
"""
from __future__ import annotations

import argparse
import re
from collections import deque
from functools import lru_cache

from . import llm
from .flat_rag import generate
from .graph_build import canon, load
from .retriever import get_retriever, tokenize

SKIP_RELATIONS = {"IN_SECTION", "NEXT", "MEMBER_OF"}   # structural: they connect everything to everything
HUB_DEGREE = 40                                        # do not expand *through* nodes busier than this
MAX_FACTS = 40
MAX_PAGES = 6


@lru_cache(maxsize=1)
def graph():
    return load()


def _label(g, n: str) -> str:
    return g.nodes[n].get("label", n)


# --------------------------------------------------------------------------- seeds
def seeds(question: str, g=None, k_pages: int = 3) -> list[str]:
    """Return seed node ids for the question, most specific first, no duplicates:
      1. every Symbol / Entity node whose canonical label occurs in the question
         (match whole words; for single-word labels require length >= 4 to avoid noise),
      2. the pages of the top-`k_pages` BM25 chunks for the question ("page:<slug>").
    """
    g = g or graph()
    q = question.lower()
    matches = []
    for n, d in g.nodes(data=True):
        if not (n.startswith("sym:") or n.startswith("ent:")):
            continue                                   # no Page / Section / Object nodes
        lbl = canon(d.get("label", ""))
        if not lbl or (" " not in lbl and len(lbl) < 4):
            continue
        if re.search(r"\b" + re.escape(lbl) + r"\b", q):
            matches.append((lbl, n))
    matches.sort(key=lambda x: (-len(x[0]), x[1]))     # longest (most specific) label first
    kept_labels: list[str] = []
    out = []
    for lbl, n in matches:
        # drop a label that is a whole-word part of a longer label already kept
        # ("map" inside "map mode"); identical labels (sym + ent of one name) are both kept
        if any(lbl != k and re.search(r"\b" + re.escape(lbl) + r"\b", k) for k in kept_labels):
            continue
        if lbl not in kept_labels:
            kept_labels.append(lbl)
        out.append(n)

    for c in get_retriever().search(question, k_pages):
        pid = f"page:{c['slug']}"
        if pid in g:
            out.append(pid)
    return list(dict.fromkeys(out))


# --------------------------------------------------------------------------- expand
def expand(g, start: list[str], hops: int = 2) -> tuple[set[str], list[tuple]]:
    """Breadth-first walk from the seeds over edges in BOTH directions (g.out_edges and
    g.in_edges), up to `hops` steps. Ignore edges whose relation is in SKIP_RELATIONS.
    A node with total degree > HUB_DEGREE may be reached but is not expanded further
    (seeds are always expanded). Returns (visited nodes, list of traversed edges as
    (u, v, data) tuples, each edge once)."""
    seed_set = {n for n in start if n in g}
    visited = set(seed_set)
    frontier = list(dict.fromkeys(n for n in start if n in g))
    edges: dict[tuple, tuple] = {}
    for _ in range(hops):
        nxt = []
        for n in frontier:
            if n not in seed_set and g.degree(n) > HUB_DEGREE:
                continue                               # hub: visited, but not expanded
            for u, v, k, d in list(g.out_edges(n, keys=True, data=True)) + \
                    list(g.in_edges(n, keys=True, data=True)):
                if d.get("relation") in SKIP_RELATIONS:
                    continue
                edges.setdefault((u, v, k), (u, v, d))
                m = v if u == n else u
                if m not in visited:
                    visited.add(m)
                    nxt.append(m)
        frontier = nxt
    return visited, list(edges.values())


# --------------------------------------------------------------------------- textualize
def _edge_score(d: dict, question_tokens: set[str], g, u, v) -> float:
    """Prefer semantic (llm) edges and edges whose endpoints share words with the question."""
    words = set(tokenize(_label(g, u) + " " + _label(g, v)))
    return {"llm": 3.0, "derived": 1.0}.get(d.get("layer"), 0.5) + len(words & question_tokens)


def textualize(g, question: str, nodes: set[str], edges: list[tuple]) -> tuple[str, list[str]]:
    """Turn the subgraph into LLM context. Returns (context text, page slugs used).

    * Facts: keep llm-layer and RELATED/LINKS_TO/MENTIONS edges, rank them with _edge_score,
      keep the top MAX_FACTS, one line each:
          Chart.layout -[REQUIRES]-> chart.load   [graph-nexus-api-chart-layout] "evidence..."
      (llm edges carry an evidence quote; other edges just the source slug).
    * Passages: for the reached pages (page:<slug> nodes), rank them by how many kept facts
      cite them, keep MAX_PAGES, and add the best BM25 chunk *from that page* for the question.
      Format passages as "[slug] text" so generate() can cite them.
    """
    qtok = set(tokenize(question))

    # 1. facts
    keep = [(u, v, d) for u, v, d in edges
            if d.get("layer") == "llm" or d.get("relation") in {"RELATED", "LINKS_TO", "MENTIONS"}]
    keep.sort(key=lambda e: -_edge_score(e[2], qtok, g, e[0], e[1]))
    keep = keep[:MAX_FACTS]
    fact_lines = []
    for u, v, d in keep:
        line = f"{_label(g, u)} -[{d.get('relation')}]-> {_label(g, v)}   [{d.get('source', '')}]"
        if d.get("layer") == "llm" and d.get("evidence"):
            line += f' "{d["evidence"]}"'
        fact_lines.append(line)

    # 2. pages: how many kept facts cite them; tie-break by best BM25 chunk score
    r = get_retriever()
    scores = r.bm25.scores(tokenize(question))
    best: dict[str, tuple[float, int]] = {}
    for i, c in enumerate(r.chunks):
        if scores[i] > best.get(c["slug"], (-1.0, -1))[0]:
            best[c["slug"]] = (scores[i], i)

    cites: dict[str, int] = {}
    for u, v, d in keep:
        cited = {d.get("source")} | {x[5:] for x in (u, v) if x.startswith("page:")}
        for s in cited:
            if s:
                cites[s] = cites.get(s, 0) + 1
    candidates = [n[5:] for n in nodes if n.startswith("page:")]
    candidates.sort(key=lambda s: (-cites.get(s, 0), -best.get(s, (0.0, -1))[0], s))
    pages = candidates[:MAX_PAGES]

    passages = []
    for s in pages:
        if s in best and best[s][1] >= 0:
            passages.append(f"[{s}] {r.chunks[best[s][1]]['text']}")

    context = "Facts:\n" + ("\n".join(fact_lines) or "(none)") + \
              "\n\nPassages:\n" + ("\n\n".join(passages) or "(none)")
    return context, pages


# --------------------------------------------------------------------------- answer
def answer(question: str, hops: int = 2, hybrid: bool = False) -> dict:
    """GraphRAG answer. hybrid=True also appends the flat-RAG top-4 chunks (graph + text)."""
    g = graph()
    start = seeds(question, g)
    nodes, edges = expand(g, start, hops)
    context, pages = textualize(g, question, nodes, edges)
    if hybrid:
        extra = [c for c in get_retriever().search(question, 4) if c["slug"] not in pages]
        context += "\n\n" + "\n\n".join(f"[{c['slug']}] {c['text']}" for c in extra)
        pages += list(dict.fromkeys(c["slug"] for c in extra))
    return {"answer": generate(question, context), "pages": pages, "seeds": start[:10],
            "subgraph": {"nodes": len(nodes), "edges": len(edges)},
            "context_tokens": llm.approx_tokens(context)}


def related(entity: str, g=None) -> list[str]:
    """Every semantic (llm-layer) edge touching an entity, for exploration in class."""
    g = g or graph()
    key = canon(entity)
    nodes = [n for n, d in g.nodes(data=True) if canon(d.get("label", "")) == key]
    out = []
    for n in nodes:
        for u, v, d in list(g.out_edges(n, data=True)) + list(g.in_edges(n, data=True)):
            if d.get("layer") == "llm":
                out.append(f"{_label(g, u)} -[{d['relation']}]-> {_label(g, v)}  [{d['source']}]")
    return sorted(set(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="*")
    ap.add_argument("--related")
    ap.add_argument("--hybrid", action="store_true")
    args = ap.parse_args()
    if args.related:
        print("\n".join(related(args.related)) or "(no semantic edges: did you build with the LLM layer?)")
    else:
        q = " ".join(args.question) or "Can I use the 3D view together with map mode?"
        out = answer(q, hybrid=args.hybrid)
        print(out["answer"], "\n\npages:", ", ".join(out["pages"]))
        print("seeds:", out["seeds"], "| subgraph:", out["subgraph"])
