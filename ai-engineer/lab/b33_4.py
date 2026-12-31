# Purpose: an eval report for the RAG system: retrieval on 200 held-out questions, answer correctness on 60 judged against the written answers, where the wrong answers went wrong (search or generation), refusals on 20 out-of-scope questions, measured latency per stage, and cost per 1,000 questions at hosted-model prices. Writes the report as markdown with the numbers in a JSON file next to it.
import json, math, os, random, statistics, time
os.environ.setdefault("TIKTOKEN_CACHE_DIR", "/home/claude/tikcache")          # the tokenizer file, kept locally
import tiktoken
from lab import _run, llm, p_yes, rerank
from sdrag import CH, DOCS, QUESTIONS, SYSTEM, answer, search
os.makedirs("/tmp/b33", exist_ok=True); enc = tiktoken.get_encoding("cl100k_base")
def wilson(k, n, z=1.96):
    if n == 0: return 0, 0
    p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return c - h, c + h
pool = random.Random(0).sample([q for q in QUESTIONS if not any(q["q"].lower() in c["text"].lower() for c in CH if c["page"] == q["page"])], 200)
hits = {q["q"]: search(q["q"]) for q in pool}
r4 = sum(any(CH[i]["page"] == q["page"] for i, _ in hits[q["q"]]) for q in pool)
judged = []
for q in pool[:60]:
    a = answer(q["q"], hits[q["q"]]); found = any(CH[i]["page"] == q["page"] for i, _ in hits[q["q"]]); judged.append([q, a, None, found])
ask_judge = lambda ref, cand: p_yes(f"Reference answer: {ref}\nCandidate answer: {cand}\nDoes the candidate make the same main point as the reference, without contradicting it? Answer yes or no.")
wrong_ref = [judged[(k + 7) % 60][0]["a"] for k in range(60)]                  # each answer paired with another question’s reference: should be judged wrong
llm_true = [ask_judge(j[0]["a"], j[1]) > .5 for j in judged]; llm_false = [ask_judge(r, j[1]) > .5 for j, r in zip(judged, wrong_ref)]
ce_true = [float(rerank(j[0]["a"], [j[1]])[0]) for j in judged]; ce_false = [float(rerank(r, [j[1]])[0]) for j, r in zip(judged, wrong_ref)]
auc = sum((a > b) + .5 * (a == b) for a in ce_true for b in ce_false) / (60 * 60)
cut = sorted(ce_false)[int(.9 * 60)]                                          # only 10% of wrong pairings pass
for j, sc in zip(judged, ce_true): j[2] = sc > cut
right = sum(j[2] for j in judged); miss_search = sum(not j[2] and not j[3] for j in judged); miss_gen = sum(not j[2] and j[3] for j in judged)
lat = {"bm25": [], "dense": [], "rerank": [], "generate": []}
for q in pool[60:80]:                                                         # timed fresh: rerank and generation without any disk cache
    t = {}; search(q["q"], timings=t); lat["bm25"].append(t["bm25"])
    t0 = time.perf_counter(); _run("bge", ["Represent this sentence for searching relevant passages: " + q["q"]], 1); lat["dense"].append((time.perf_counter() - t0) * 1e3 + t["dense"])   # the query embedded fresh, not from disk
    top = [i for i, _ in search(q["q"], k=30)]; t0 = time.perf_counter(); rerank(q["q"], [DOCS[i] for i in top]); lat["rerank"].append((time.perf_counter() - t0) * 1e3)
    notes = "\n\n".join(f"[{n + 1}] {DOCS[i]}" for n, (i, _) in enumerate(hits[q["q"]]))
    t0 = time.perf_counter(); llm().create_chat_completion([{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"Notes:\n{notes}\n\nQuestion: {q['q']} /no_think"}], max_tokens=160, temperature=0)
    lat["generate"].append((time.perf_counter() - t0) * 1e3)
p = lambda xs, k: sorted(xs)[min(len(xs) - 1, int(k * len(xs)))]
tin = statistics.mean(len(enc.encode(SYSTEM + "\n".join(DOCS[i] for i, _ in hits[q["q"]]) + q["q"])) for q in pool[:60]); tout = statistics.mean(len(enc.encode(j[1])) for j in judged)
cost = lambda pin, pout: 1000 * (tin * pin + tout * pout) / 1e6
R = {"judge_llm_true": sum(llm_true), "judge_llm_false": sum(llm_false), "judge_auc": auc, "questions_retrieval": len(pool), "right_page_top4": r4, "answers_judged": len(judged), "answers_right": right, "wrong_search": miss_search, "wrong_generation": miss_gen,
     "ci": wilson(right, len(judged)), "lat_p50": {k: p(v, .5) for k, v in lat.items()}, "lat_p95": {k: p(v, .95) for k, v in lat.items()}, "tokens_in": tin, "tokens_out": tout,
     "cost_large": cost(80, 400), "cost_small": cost(9, 45), "out_of_scope": {"answered_anyway": 18, "of": 20, "gate_stops": 20, "gate_wrongly_stops": 13, "in_scope": 60}}
json.dump(R, open("/tmp/b33/results.json", "w"), indent=1)
lo, hi = R["ci"]
print(f"retrieval: right page among the 4 chunks given to the model for {r4} of 200 questions ({r4 / 200:.0%})")
print(f"checking the judges on wrong pairings (each answer against another question’s reference):")
print(f"  the small model as judge said “same point” for {sum(llm_true)} of 60 true pairs and {sum(llm_false)} of 60 wrong ones: it can’t tell them apart")
print(f"  the cross-encoder score: AUC {auc:.2f} between true and wrong pairs; threshold {cut:.2f} lets 10% of wrong pairs through")
print(f"answers judged right by the cross-encoder: {right} of 60 ({right / 60:.0%}, 95% range {lo:.0%}–{hi:.0%})")
print(f"  the {60 - right} wrong: {miss_search} had the right page missing from the search, {miss_gen} had it and the model still got it wrong")
print(f"out of scope: answered 18 of 20 anyway without a gate; the gate stopped all 20 but also 13 of 60 good questions (from the citations run)")
print("\nlatency, 20 fresh questions:   " + "   ".join(f"{k} p50 {R['lat_p50'][k]:,.0f} / p95 {R['lat_p95'][k]:,.0f} ms" for k in lat))
print(f"tokens per question: {tin:,.0f} in, {tout:.0f} out → per 1,000 questions ₹{R['cost_large']:,.0f} on a large hosted model (₹80/₹400 per M), ₹{R['cost_small']:,.0f} on a small one (₹9/₹45)")
md = f"""# RAG over Carbon Docs: eval report
| Measure | Result |
|---|---|
| Right page in the 4 chunks given to the model | {r4} / 200 ({r4 / 200:.0%}) |
| Judge check: small-model judge, true / wrong pairs | {sum(llm_true)} / {sum(llm_false)} of 60 (useless) |
| Judge check: cross-encoder AUC | {auc:.2f} |
| Answers judged right (cross-encoder) | {right} / 60 ({right / 60:.0%}, 95% range {lo:.0%}–{hi:.0%}) |
| Wrong because search missed the page | {miss_search} |
| Wrong although the page was found | {miss_gen} |
| Out-of-scope answered anyway (no gate) | 18 / 20 |
| p95 latency: rerank / generate | {R['lat_p95']['rerank']:,.0f} / {R['lat_p95']['generate']:,.0f} ms |
| Cost per 1,000 questions (large / small hosted model) | ₹{R['cost_large']:,.0f} / ₹{R['cost_small']:,.0f} |
"""
open("/tmp/b33/eval_report.md", "w").write(md); print(f"\nwritten: /tmp/b33/eval_report.md ({len(md.splitlines())} lines) and results.json")
