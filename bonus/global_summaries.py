"""Bonus 2 (tự học) — GraphRAG "global search" bằng community summaries.

    python bonus/global_summaries.py --dry     # chỉ chia cộng đồng, không gọi LLM
    python bonus/global_summaries.py           # tóm tắt cộng đồng + trả lời + chấm

1. Đồ thị trang–trang từ cạnh RELATED (trọng số = số thực thể chung) → Louvain (networkx).
2. Mỗi cộng đồng: gom facts của các trang (out/page_notes.json) → model strong viết "community report"
   (chủ đề + key facts giữ đủ các danh sách/liệt kê, mỗi ý ghi [slug]).
3. Trả lời câu hỏi kiểu global: xếp hạng các report bằng BM25, ghép top-3 → generate() dùng chung.
4. Chấm bằng benchmark.judge() trên các câu aggregation (q07, q21) + q11 để tham khảo; so với 6 hệ thống.

Không sửa kb/, không ghi đè out/benchmark.md. Kết quả: out/bonus/communities.md, out/bonus/global_results.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kb import benchmark, config, llm                     # noqa: E402
from kb.crawl import load_pages                           # noqa: E402
from kb.flat_rag import generate                          # noqa: E402
from kb.graph_build import load                           # noqa: E402
from kb.retriever import BM25, tokenize                   # noqa: E402

OUT = config.OUT / "bonus"
OUT.mkdir(exist_ok=True)
QIDS = ["q07", "q21", "q11"]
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


def communities(g) -> list[list[str]]:
    P = nx.Graph()
    for u, v, d in g.edges(data=True):
        if d["relation"] == "RELATED":
            P.add_edge(u, v, weight=d.get("weight", 1))
    comms = nx.community.louvain_communities(P, weight="weight", seed=0)
    out = []
    for c in sorted(comms, key=len, reverse=True):
        out.append(sorted((n[5:] for n in c), key=lambda s: -P.degree(f"page:{s}", weight="weight")))
    return out


def community_text(slugs, notes, titles) -> str:
    parts, size = [], 0
    for s in slugs:
        facts = notes.get(s, {}).get("facts", [])[:MAX_FACTS_PER_PAGE]
        block = f"## {titles.get(s, s)} [{s}]\n" + "\n".join(f"- {f}" for f in facts)
        if size + len(block) > MAX_CHARS:
            break
        parts.append(block)
        size += len(block)
    return "\n\n".join(parts)


def main() -> None:
    dry = "--dry" in sys.argv
    g = load()
    notes = json.loads((config.OUT / "page_notes.json").read_text(encoding="utf-8"))
    titles = {p["slug"]: p["title"] for p in load_pages()}
    comms = communities(g)
    covered = sum(len(c) for c in comms)
    print(f"{len(comms)} cộng đồng Louvain, phủ {covered}/110 trang (trang không có cạnh RELATED bị bỏ)")
    for i, c in enumerate(comms):
        print(f"  C{i}: {len(c):2d} trang — {', '.join(c[:5])}{' …' if len(c) > 5 else ''}")
    if dry:
        return

    texts = [community_text(c, notes, titles) for c in comms]
    llm.reset_usage()
    reports = llm.pmap(lambda t: llm.chat(f"Facts grouped by source page:\n\n{t}\n\nWrite the community report.",
                                          system=SUMMARY_SYSTEM, tier="strong", max_tokens=1500).strip(), texts)
    u = llm.reset_usage()
    index_cost = {"communities": len(comms), "calls": u.calls, "input_tokens": u.input_tokens,
                  "output_tokens": u.output_tokens, "cost_usd": round(u.cost_usd(), 4)}
    (OUT / "communities.md").write_text("\n\n---\n\n".join(
        f"<!-- C{i}: {', '.join(c)} -->\n{r}" for i, (c, r) in enumerate(zip(comms, reports))), encoding="utf-8")
    print("index (community summaries):", index_cost)

    bm = BM25([tokenize(r) for r in reports])
    qs = {q["id"]: q for q in benchmark.load_questions()}
    known = set(titles)

    def run(qid):
        q = qs[qid]
        llm.reset_usage()
        top = [i for i, _ in bm.top(tokenize(q["question"]), TOP_REPORTS)]
        context = "\n\n".join(f"[community C{i}]\n{reports[i]}" for i in top)
        ans = generate(q["question"], context)
        cost = llm.reset_usage()
        cited = [s for s in dict.fromkeys(__import__("re").findall(r"\[([a-z0-9][a-z0-9-]*)\]", context)) if s in known]
        verdict = benchmark.judge(q, ans)
        llm.reset_usage()
        return {"id": qid, "type": q["type"], "communities": top, "answer": ans, "score": verdict["score"],
                "reason": verdict["reason"], "recall": benchmark.page_recall(cited, q["gold_pages"]),
                "calls": cost.calls, "input_tokens": cost.input_tokens, "cost_usd": round(cost.cost_usd(), 5),
                "context_tokens": llm.approx_tokens(context)}

    results = llm.pmap(run, QIDS)
    (OUT / "global_results.json").write_text(json.dumps({"index": index_cost, "results": results},
                                                         ensure_ascii=False, indent=1), encoding="utf-8")

    bench = {}
    for line in (config.OUT / "bench_results.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        bench[(r["system"], r["id"])] = r["score"]
    systems = ["flat", "agentic", "wiki", "graph", "hybrid"]
    print("\n| câu | type | " + " | ".join(systems) + " | **global** | recall global | ctx tokens |")
    print("|---|---|" + "---|" * len(systems) + "---|---|---|")
    for r in results:
        print(f"| {r['id']} | {r['type']} | " + " | ".join(str(bench.get((s, r['id']), '–')) for s in systems)
              + f" | **{r['score']}** | {r['recall']} | {r['context_tokens']} |")
    for r in results:
        print(f"\n{r['id']} communities {r['communities']} · judge: {r['reason']}\n  answer: {' '.join(r['answer'].split())[:500]}")


if __name__ == "__main__":
    main()
