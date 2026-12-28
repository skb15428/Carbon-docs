# Purpose: the confidence interval on a pass rate in three ways: textbook formula, Wilson, bootstrap. Which one keeps its promise "true value inside in 95% of cases", above all near 100%? Plus the rule of three for "no failure seen".
import numpy as np
def simple(k, n): p = k / n; d = 1.96 * np.sqrt(p * (1 - p) / n); return p - d, p + d
def wilson(k, n, z=1.96): p = k / n; m = (p + z * z / (2 * n)) / (1 + z * z / n); d = z / (1 + z * z / n) * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return m - d, m + d
def boot(k, n, rng=np.random.default_rng(0), B=4000): x = rng.binomial(n, k / n, B) / n; return tuple(np.quantile(x, (.025, .975)))          # draw n answers with replacement from the n you have, 4,000 times
if __name__ == "__main__":
    print(f"{'':14} {'simple formula':>18} {'Wilson':>18} {'bootstrap':>18}"); [print(f"{k:4} of {n:<6} " + " ".join(f"{max(-9, a) * 100:8.1f} – {b * 100:5.1f}%" for a, b in (simple(k, n), wilson(k, n), boot(k, n)))) for k, n in ((44, 60), (80, 100), (98, 100), (50, 50), (800, 1000))]
    r = np.random.default_rng(1); print("\ntrue value inside the interval (should be 95%):        simple | Wilson | bootstrap")
    for p, n in ((.8, 30), (.8, 100), (.95, 50), (.95, 100), (.99, 100), (.99, 500)):
        ks = r.binomial(n, p, 4000); T = {k: (simple(k, n), wilson(k, n), boot(k, n, B=2000)) for k in set(ks.tolist())}; print(f"  really {p:.0%}, {n:4} questions {'':21} " + " | ".join(f"{np.mean([T[k][j][0] <= p <= T[k][j][1] for k in ks]):6.0%}" for j in range(3)))
    print("\nno failure in n attempts → the true failure rate is, with 95% certainty, at most 3 / n:"); [print(f"  0 of {n:5}: at most {3 / n:.1%} (exactly {1 - .05 ** (1 / n):.2%})") for n in (20, 50, 300, 3000)]
