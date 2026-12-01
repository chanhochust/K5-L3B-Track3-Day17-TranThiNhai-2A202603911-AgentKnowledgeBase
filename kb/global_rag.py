"""Bonus — GraphRAG "global search" with community summaries (Edge et al., 2024, arXiv:2404.16130).

    python -m kb.global_rag --build                                   # Louvain + one report per community
    python -m kb.global_rag "Which centrality measures take link direction into account?"

The local GraphRAG in graph_rag.py walks a few hops around the entities a question names. Corpus-wide
"aggregation" questions need the opposite: a summary of every theme. Here:

  1. communities  Louvain on the page–page graph (RELATED edges, weight = shared entities)
  2. summarize    per community: facts of its pages (out/page_notes.json) → one report (strong model)
  3. answer       rank the reports by BM25 for the question, give the top-k to the shared generate()

Reports are cached in out/communities.json; every LLM call is cached by kb.llm as usual.
Note: written with an AI assistant after the graded submission (self-study, not graded).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from functools import lru_cache

import networkx as nx

from . import config, llm
from .crawl import load_pages
from .flat_rag import generate
from .graph_build import load
from .retriever import BM25, tokenize

COMMUNITIES_FILE = config.OUT / "communities.json"
TOP_REPORTS = 3
MAX_FACTS_PER_PAGE = 8
MAX_CHARS = 14000

SUMMARY_SYSTEM = """You write one community report for a cluster of related pages from the Graph Nexus
JavaScript SDK docs (GraphRAG global search). Use ONLY the facts given.
Write markdown:
# <short title of the theme>
<3-5 sentence overview of what this cluster covers>
## Key facts
- one bullet per important fact; keep enumerations COMPLETE (every item of a list of measures,
  languages, options, removed APIs...), keep exact API names and defaults; end each bullet with [slug]
## Contradictions
- facts from different pages that disagree, citing both slugs; or "None found."."""


def communities(g=None, seed: int = 0) -> list[list[str]]:
    """Louvain communities of the page graph, largest first; pages sorted by weighted degree."""
    g = g if g is not None else load()
    P = nx.Graph()
    for u, v, d in g.edges(data=True):
        if d["relation"] == "RELATED":
            P.add_edge(u, v, weight=d.get("weight", 1))
    comms = nx.community.louvain_communities(P, weight="weight", seed=seed)
    # deterministic order (ties broken by slug): set iteration order changes between Python runs,
    # which would change the prompts and miss the LLM cache
    ordered = [sorted((n[5:] for n in c), key=lambda s: (-P.degree(f"page:{s}", weight="weight"), s)) for c in comms]
    return sorted(ordered, key=lambda c: (-len(c), c[0]))


def _community_text(slugs: list[str], notes: dict, titles: dict) -> str:
    parts, size = [], 0
    for s in slugs:
        facts = notes.get(s, {}).get("facts", [])[:MAX_FACTS_PER_PAGE]
        block = f"## {titles.get(s, s)} [{s}]\n" + "\n".join(f"- {f}" for f in facts)
        if size + len(block) > MAX_CHARS:
            break
        parts.append(block)
        size += len(block)
    return "\n\n".join(parts)


def build() -> dict:
    """Detect communities, write one report each, save out/communities.json, record the index cost."""
    notes_file = config.OUT / "page_notes.json"
    if not notes_file.exists():
        raise SystemExit("out/page_notes.json missing: run `python -m kb.compile_wiki` first")
    notes = json.loads(notes_file.read_text(encoding="utf-8"))
    titles = {p["slug"]: p["title"] for p in load_pages()}
    comms = communities()
    texts = [_community_text(c, notes, titles) for c in comms]
    llm.reset_usage()
    reports = llm.pmap(lambda t: llm.chat(f"Facts grouped by source page:\n\n{t}\n\nWrite the community report.",
                                          system=SUMMARY_SYSTEM, tier="strong", max_tokens=1500).strip(), texts)
    u = llm.reset_usage()
    COMMUNITIES_FILE.write_text(json.dumps([{"pages": c, "report": r} for c, r in zip(comms, reports)],
                                           ensure_ascii=False, indent=1), encoding="utf-8")
    stats = {"communities": len(comms), "pages_covered": sum(map(len, comms)), "calls": u.calls,
             "input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
             "llm_seconds": round(u.seconds, 1), "cost_usd": round(u.cost_usd(), 4)}
    # kept apart from out/index_costs.json, which belongs to the graded submission
    (config.OUT / "global_index_cost.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    return stats


@lru_cache(maxsize=1)
def _reports() -> tuple[list[dict], BM25]:
    if not COMMUNITIES_FILE.exists():
        raise SystemExit("out/communities.json missing: run `python -m kb.global_rag --build` first")
    data = json.loads(COMMUNITIES_FILE.read_text(encoding="utf-8"))
    return data, BM25([tokenize(c["report"]) for c in data])


def answer(question: str, k: int = TOP_REPORTS) -> dict:
    data, bm = _reports()
    top = [i for i, _ in bm.top(tokenize(question), k)]
    context = "\n\n".join(f"[community C{i}]\n{data[i]['report']}" for i in top)
    known = {p["slug"] for p in load_pages()}
    cited = [s for s in dict.fromkeys(re.findall(r"\[([a-z0-9][a-z0-9-]*)\]", context)) if s in known]
    return {"answer": generate(question, context), "pages": cited, "communities": top,
            "context_tokens": llm.approx_tokens(context)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="*")
    ap.add_argument("--build", action="store_true", help="detect communities and summarize them")
    args = ap.parse_args()
    if args.build:
        print(json.dumps(build(), indent=2))
        print(f"Wrote {COMMUNITIES_FILE}")
    if args.question:
        out = answer(" ".join(args.question))
        print(out["answer"], "\n\ncommunities:", out["communities"], "| pages:", ", ".join(out["pages"]))
    if not args.build and not args.question:
        ap.print_help()
        sys.exit(1)
