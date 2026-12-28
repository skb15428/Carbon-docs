# Purpose: the loop: read, one change, measure, keep or throw away. Seven versions of the assistant on the same 60 questions. For each change: how many questions were won, how many lost, and would you have kept it by the total alone?
from evalset import VERSIONS, run
prev = None; names = list(VERSIONS); base = "v2 + “only from the sources”"
R = {v: run(v) for v in names}; print(f"{'change':34} right | won | lost | must refuse, of 9 | words | compared with")
for i, v in enumerate(names):
    p = {"v1 first try": None, "v5 + reranker": "v4 + only 2 passages", "v6 + refuses when nothing fits": "v4 + only 2 passages", "v7 + polite": "v4 + only 2 passages", "v4 + only 2 passages": base, "v3 + 8 passages": base, base: "v1 first try"}[v]; a = [r["ok"] for r in R[v]]; b = [r["ok"] for r in R[p]] if p else a
    print(f"{v:34} {sum(a):5} | {sum(x and not y for x, y in zip(a, b)):3} | {sum(y and not x for x, y in zip(a, b)):4} | {sum(r['ok'] for r in R[v] if r['kind'] == 'should refuse'):17} | {sum(len(r['answer'].split()) for r in R[v]) / 60:5.0f} | {p[:2] if p else '–'}")
hard = [r["q"] for k, r in enumerate(R[names[0]]) if not any(R[v][k]["ok"] for v in names)]; easy = sum(all(R[v][k]["ok"] for v in names) for k in range(60)); print(f"\nright in every version: {easy} of 60; wrong in every version: {len(hard)}: " + "; ".join(hard[:4]))
