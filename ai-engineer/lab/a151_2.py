# Purpose: measure drift with two tools: PSI (how far have the shares per drawer moved?) and KS (the largest distance between two curves). When do they ring, and why does the p-value ring every day once you have enough customers?
import numpy as np
from scipy.stats import ks_2samp
from a151_1 import psi
def pair(n, shift, seed): r = np.random.default_rng(seed); return r.gamma(3, 700, n), r.gamma(3, 700, n) * (1 + shift)
if __name__ == "__main__":
    a, b = pair(5000, .25, 0); q = np.quantile(a, np.linspace(0, 1, 6)[1:-1]); A, B = [np.bincount(np.searchsorted(q, x), minlength=5) / len(x) for x in (a, b)]; print("PSI by hand, prices 25% higher, five drawers\nthen | now  | (now − then) × ln(now ÷ then)"); [print(f"{x:.0%}  | {z:3.0%}  | {(z - x) * np.log(z / x):.3f}") for x, z in zip(A, B)]; print(f"together {((B - A) * np.log(B / A)).sum():.3f}\n")
    print("customers | change | PSI   | KS distance | KS rings (p < 1%)")
    for n in (200, 5_000, 200_000):
        for s in (0, .02, .25): R = [(psi(*pair(n, s, i)), ks_2samp(*pair(n, s, i))) for i in range(20)]; print(f"{n:9,} | {s:5.0%}  | {np.mean([p for p, _ in R]):.3f} | {np.mean([k.statistic for _, k in R]):.3f}       | {np.mean([k.pvalue < .01 for _, k in R]):.0%} of the days")
    print("\nwith few customers PSI is large just by chance; with many the p-value rings at a change of 2% that matters to nobody. So: a fixed distance as the limit, and at least some thousand customers")
