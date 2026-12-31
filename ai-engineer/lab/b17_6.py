# Purpose: step 6: fail the build. A gate that runs in the pipeline: the candidate against the baseline on the same cases. It fails if it's clearly worse (the whole range below zero), or if a must-pass case that passed before fails now. The exit code tells the pipeline.
import sys, numpy as np
from b17_1 import load
from b17_2 import V, run
from b17_3 import code
from b17_5 import compare
def gate(baseline, candidate):
    rows, fp = load(); d, lo, hi, w, l, p = compare(baseline, candidate, rows, fp); A, B = (run(v, V[v], rows, fp)[0] for v in (baseline, candidate))
    broken = [b["id"] for a, b in zip(A, B) if "must-pass" in a["tags"] and code(a) and not code(b)]; fails = []
    if hi < 0: fails.append(f"clearly worse: {d:+.0%} (range {lo:+.0%} to {hi:+.0%})")
    if broken: fails.append(f"must-pass cases that broke: {', '.join(broken)}")
    print(f"exam {fp}, 60 cases | {baseline} → {candidate}: {d:+.0%} (range {lo:+.0%} to {hi:+.0%}), better on {w}, worse on {l}")
    print("   FAILED: " + "; ".join(fails) if fails else "   passed" + ("  (worse, but not clearly: look at the cases that changed)" if d < 0 else "")); return 1 if fails else 0
if __name__ == "__main__":
    codes = [gate("v3 + 8 passages", c) for c in ("v6 + refuses when nothing fits", "v7 + polite", "v8 + one sentence")]; print(f"\nexit codes for the pipeline: {codes}  (0 = go on, 1 = stop the release)")
