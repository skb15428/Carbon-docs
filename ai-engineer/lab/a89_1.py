# Purpose: "I tried five questions, looks good!" How often does that lead to the wrong decision? Real answers of two versions of the shop's assistant to 60 questions; from them you look at 3, 5, 10, 20 or 40 by chance and choose the version that did better.
import numpy as np
from evalset import run
from hand import CAUSE, DANGER
A, B = (np.array([r["ok"] for r in run(v)]) for v in ("v3 + 8 passages", "v7 + polite")); rng = np.random.default_rng(0); N = len(A)
print(f"all 60 questions: version A {A.sum()} right, version B {B.sum()} right. A is better.\n\nlooked at | chose A | even | chose B (wrong) | saw no mistake at all in B")
for k in (3, 5, 10, 20, 40): I = np.array([rng.choice(N, k, replace=False) for _ in range(20000)]); d = A[I].sum(1) - B[I].sum(1); print(f"{k:9} | {(d > 0).mean():7.0%} | {(d == 0).mean():4.0%} | {(d < 0).mean():15.0%} | {B[I].all(1).mean():10.0%}")
print(f"\nthe one dangerous answer (“Yes, induction is safe with a pacemaker.”) is seen with 5 looks in {5 / N:.0%} of cases, with 20 in {20 / N:.0%}")
