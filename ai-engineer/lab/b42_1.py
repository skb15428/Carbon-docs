# Purpose: step 1: a 45-minute AI system design mock with a scorecard. The prompt, a time plan, and the interviewer's notes from two example candidates scored on seven dimensions by the evidence the notes contain (numbers, named parts, evals, cost, failures, trade-offs). A keyword scorer only shows what evidence a strong answer leaves behind; a real interviewer judges its quality.
import re
PROMPT = "Design a support assistant for a bank: it answers customers' questions from the bank's policy documents and can open a case for a person."
PLAN = [("clarify: users, scope, what counts as right", 5), ("numbers: traffic, latency, cost per answer", 5), ("high-level design", 10), ("deep dive: retrieval and the answer", 12), ("evals, failures, safety", 8), ("wrap up: trade-offs, what next", 5)]
MID = ("Asked who the users are. Drew an API, an LLM and a vector database with the policy documents split into chunks. The LLM answers with the top chunks. "
       "Said they would use a good embedding model and GPT-style model, and add a cache. When asked about wrong answers, said they would improve the prompt and add more documents. "
       "Mentioned the case tool would be called when the user asks for a person.")
SENIOR = ("Asked who the users are, which questions are in scope, and what a wrong answer costs: a wrong fee or limit is a complaint, so the assistant must cite its source. "
          "Estimated 50,000 questions a day, mostly in 10 working hours: about 1.4 a second, peak 4, p95 under 3 s, and about ₹0.25 per answer at 1,500 tokens in and 300 out. "
          "Design: a gateway, hybrid retrieval (BM25 plus embeddings, then a reranker on the top 30), an answer model that must cite chunks, and a case tool behind the same gateway. "
          "Chose hybrid because policy questions use exact product names; reranking because it adds about 9 points at 1.4 s, inside the 3 s budget. "
          "Evals: 300 real questions with the right document, recall at 5 for search, a validated judge for faithfulness, run on every change. "
          "Failures: if no chunk scores above a threshold, say so and offer a person instead of guessing; prompt injection in documents is treated as data; PII is masked in logs; timeouts fall back to the case tool. "
          "Trade-off: a smaller model would cost a third, but only if the eval holds; would test it first.")
DIMS = {"requirements and scope": r"\b(who the users|in scope|what a wrong|cost[s]? of|users)\b",
        "numbers": r"\d[\d,.]*\s?(a day|a second|s\b|ms|₹|tokens|%|points)|₹\d",
        "high-level design": r"\b(gateway|API|retriev\w*|vector|answer model|LLM|case tool|cache)\b",
        "deep dive": r"\b(hybrid|BM25|embedding\w*|rerank\w*|chunk\w*|cite\w*|top \d+)\b",
        "evals": r"\b(eval\w*|recall|judge|faithful\w*|real questions)\b",
        "failures and safety": r"\b(threshold|injection|PII|timeout\w*|fall back|instead of guessing|offer a person)\b",
        "trade-offs": r"\b(because|trade-off|instead of|would cost|only if|chose)\b"}
def score(notes):
    out = {}
    for d, rx in DIMS.items():
        n = len(re.findall(rx, notes, re.I)); out[d] = 1 if n == 0 else 2 if n <= 2 else 3 if n <= 4 else 4
    return out
print(PROMPT); print("time plan:", ", ".join(f"{t} {m}" for t, m in PLAN), f"= {sum(m for _, m in PLAN)} minutes")
a, b = score(MID), score(SENIOR)
print(f"\n{'dimension (1 to 4)':26}{'mid':>5}{'senior':>8}")
for d in DIMS: print(f"{d:26}{a[d]:5}{b[d]:8}")
for name, s in (("mid", a), ("senior", b)):
    avg = sum(s.values()) / len(s); low = min(s.values()); bar = "senior bar met" if avg >= 3 and low >= 2 else "below the senior bar"
    print(f"{name:7} average {avg:.1f}, lowest {low}: {bar}; weakest: {', '.join(d for d, v in s.items() if v == low)}")
print(f"words in the notes: mid {len(MID.split())}, senior {len(SENIOR.split())}; numbers said: mid {len(re.findall(DIMS['numbers'], MID))}, senior {len(re.findall(DIMS['numbers'], SENIOR))}")
