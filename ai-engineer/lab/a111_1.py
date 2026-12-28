# Purpose: reading and writing get in each other's way on one card. The promise: first token within 1 s AND never a gap over 60 ms (for 95 of 100 people). Is there any portion size for reading with which one kind of server keeps both?
import numpy as np
from gpusim import run, work
def quality(R, t0=1., gap=.06): D = [r for r in R if r.end]; a = np.array([r.first - r.t <= t0 for r in D]); b = np.array([max(r.gaps, default=0) <= gap for r in D]); return a.mean() * len(D) / len(R), b.mean() * len(D) / len(R), (a & b).mean() * len(D) / len(R)
if __name__ == "__main__":
    print("questions of 3,000 tokens (documents), answers of 200, 70B on 2 × H100\npeople/s | read per round | first token in time | no gap over 60 ms | both")
    for rate in (1., 2.):
        for c in (128, 256, 512, 1024, 4096, None): a, b, ab = quality(run(work(rate, 200, 0, inp=2200, out=200), chunk=c, until=300)); print(f"{rate:8} | {str(c or 'all at once'):14} | {a:19.0%} | {b:17.0%} | {ab:.0%}")
