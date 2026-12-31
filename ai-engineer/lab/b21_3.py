# Purpose: judge a sample of answers: production answers have no answer key, so a judge model reads a random sample. How close is the sample to the truth, and how far can the judge itself be trusted?
import json, math, random, numpy as np
from lab import p_yes
import rag

rows = json.load(open("/tmp/traces.json")); truth = np.array([r["ok"] for r in rows])
def judge(r):                                                             # the small model as judge: does the answer follow from the sources it was given?
    hits = [p for p in rag.P if p[0] in r["ids"]]
    return p_yes(f"Sources:\n{rag.sources(hits)}\n\nQuestion: {r['q']}\nAnswer: {r['answer']}\n\nIs the answer correct and supported by the sources? Answer yes or no.") >= .5
J = np.array([judge(r) for r in rows])
print(f"truth (answer key): {truth.mean():.0%} right; the judge says {J.mean():.0%} good; it agrees with the key on {(J == truth).mean():.0%} of the 60")
print(f"  judge says good, key says wrong: {int((J & ~truth).sum())};  judge says bad, key says right: {int((~J & truth).sum())}")
def wilson(k, n, z=1.96):
    p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return c - h, c + h
rnd = random.Random(0)
print("\nrandom samples, judged by the answer key (what a person checking would see):")
for n in (10, 20, 40):
    est = [truth[rnd.sample(range(60), n)].mean() for _ in range(2000)]; lo, hi = wilson(round(truth.mean() * n), n)
    print(f"  sample of {n:2}: estimates from {np.percentile(est, 2.5):.0%} to {np.percentile(est, 97.5):.0%} in 95% of draws (the formula says {lo:.0%}–{hi:.0%}); truth {truth.mean():.0%}")
print("\nby kind of question (key / judge):")
for kind in sorted({r["kind"] for r in rows}):
    m = np.array([r["kind"] == kind for r in rows]); print(f"  {kind:12} {m.sum():2} questions: {truth[m].mean():4.0%} / {J[m].mean():4.0%}")
