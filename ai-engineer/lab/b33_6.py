# Purpose: the write-up: the project’s README written from the measured results (the eval report’s JSON and the earlier runs’ numbers), with a short problem statement, the design and why, a results table, the failures, and what I’d do next; then every number in it is checked against the logs, so the write-up can’t claim what wasn’t measured.
import json, re
R = json.load(open("/tmp/b33/results.json"))
retrieval = {"BM25": (65, .527, 8), "dense (bge)": (55, .428, 11), "hybrid (RRF)": (64, .509, 19), "hybrid + rerank": (73, .605, 1415)}   # from the search run
lo, hi = R["ci"]
doc = f"""# Ask Carbon Docs: RAG over 162 system-design pages

**Problem.** Answer system-design questions from this site’s own pages, with a citation for every sentence, and say so when the pages don’t cover it.

**Data.** 162 HTML pages → 1,132 sections → 2,823 chunks of up to 180 words (page and heading kept on each). 2,920 interview questions with written answers held out as the eval set; 89 that appeared word for word in the index were dropped.

**Design.** BM25 and bge embeddings fused with reciprocal rank fusion, the top 30 reranked by a cross-encoder, the best 4 given to a 0.6B model that must cite note numbers. A gate on the top rerank score refuses before calling the model. Served with FastAPI, every stage an OpenTelemetry span.

| Retrieval (200 questions) | right page in top 5 | MRR@10 | ms a query |
|---|---|---|---|
""" + "".join(f"| {m} | {a}% | {b:.3f} | {c:,} |\n" for m, (a, b, c) in retrieval.items()) + f"""
| Answers and service | result |
|---|---|
| Right page among the 4 notes | {R['right_page_top4']} / {R['questions_retrieval']} |
| Answers right (cross-encoder judge, AUC {R['judge_auc']:.2f}) | {R['answers_right']} / {R['answers_judged']}, 95% range {lo:.0%}–{hi:.0%} |
| Wrong: search missed / model missed | {R['wrong_search']} / {R['wrong_generation']} |
| Out-of-scope answered without a gate | {R['out_of_scope']['answered_anyway']} / {R['out_of_scope']['of']} |
| p95 latency: rerank / generate | {R['lat_p95']['rerank']:,.0f} / {R['lat_p95']['generate']:,.0f} ms |
| Cost per 1,000 questions, large / small hosted model | ₹{R['cost_large']:,.0f} / ₹{R['cost_small']:,.0f} |

**What didn’t work.** Fusion didn’t beat BM25 alone (64% against 65%); the reranker added 8 points for 1,415 ms a query. The small model as a judge said “right” to all 60 wrong pairings, so it was replaced by a cross-encoder check. Most wrong answers ({R['wrong_generation']} of {R['answers_judged'] - R['answers_right']}) had the right page and the model still missed.

**Next.** A larger generator (most errors are generation), a tuned gate (−5.7 kept real questions and stopped 90% of out-of-scope on unseen data), streaming the answer, and a labelled set of real user questions.
"""
open("/tmp/b33/WRITEUP.md", "w").write(doc)
print(doc)
logs = " ".join(open(f"/tmp/out/b33_{k}.txt").read() for k in (1, 2, 3, 4, 5, 7)) + json.dumps(R)
norm = lambda x: x.replace(",", "").replace("−", "-").rstrip(".%")
nums = {norm(n) for n in re.findall(r"−?\d[\d,]*\.?\d*%?", doc)}
have = {norm(n) for n in re.findall(r"−?-?\d[\d,]*\.?\d*%?", logs)} | {f"{float(v):.0f}" for v in re.findall(r"\d+\.\d+", json.dumps(R))}
KNOWN = {"0.6": "the model’s size in billions", "30": "how many chunks are reranked: a setting"}   # facts, not measurements
missing = sorted(n for n in nums if n not in have and n not in KNOWN and not (n.isdigit() and int(n) <= 10))   # small counts (top 4, top 5) are design, not results
found = sum(n in have for n in nums); small = sum(n not in have and n.isdigit() and int(n) <= 10 for n in nums); known = sum(n in KNOWN and n not in have for n in nums)
print(f"{len(doc.split())} words; {len(nums)} distinct numbers: {found} found in the run logs, {small} small design counts, {known} settings or facts; not found anywhere: {missing or 'none'}")
