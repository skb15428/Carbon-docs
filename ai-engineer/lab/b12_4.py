# Purpose: step 4: the exam of 30 questions, for two versions of the pipeline: 4 nearest texts, or 20 put in order by a reranker. Answers, refusals, and a range for the difference, because 30 questions are few.
import numpy as np
from b12_1 import Library, load, hit
from b12_2 import SYSTEM, exam, prompt
from lab import ask
from shop import refused, right
def score(L, rr):
    good, bad = exam(); out = []
    for x in good: P = L.search(x[0], rr=rr); a = ask(prompt(x[0], P), SYSTEM, max_tokens=80); out.append(("answer", hit(P, x), right(a, x[1])))
    for x in bad: P = L.search(x[0], rr=rr); a = ask(prompt(x[0], P), SYSTEM, max_tokens=80); out.append(("refuse", None, refused(a)))
    return out
if __name__ == "__main__":
    L = Library(load()); A, B = score(L, False), score(L, True)
    for name, R in (("4 nearest", A), ("20 → reranker → 4", B)): a = [r for r in R if r[0] == "answer"]; b = [r for r in R if r[0] == "refuse"]; print(f"{name:20} right text found {np.mean([r[1] for r in a]):4.0%} | answer right {np.mean([r[2] for r in a]):4.0%} of 21 | refused rightly {np.mean([r[2] for r in b]):4.0%} of 9 | all 30: {np.mean([r[2] for r in R]):4.0%}")
    x, y = np.array([r[2] for r in A]), np.array([r[2] for r in B]); I = np.random.default_rng(0).integers(0, 30, (10_000, 30)); d = y[I].mean(1) - x[I].mean(1); print(f"\nreranker minus without: {y.mean() - x.mean():+.0%}; 95% of 10,000 redrawn exams between {np.percentile(d, 2.5):+.0%} and {np.percentile(d, 97.5):+.0%}; better on {int((y & ~x).sum())} questions, worse on {int((x & ~y).sum())}")
    good, bad = exam(); print("\nwhere the reranker helped:", [q[0] for q, a, b in zip(good + bad, x, y) if b and not a][:3]); print("where it hurt:", [q[0] for q, a, b in zip(good + bad, x, y) if a and not b][:3])
