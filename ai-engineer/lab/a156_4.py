# Purpose: “it'll cost ₹40,000 a month.” Where from? Five assumptions, each with a smallest, likely and largest value, 100,000 combinations. What's the range, and which assumption decides? That one gets measured first.
import numpy as np
A = {"questions a month": (30_000, 60_000, 140_000), "tokens read per question": (1_500, 2_600, 9_000), "tokens written": (120, 220, 600), "calls per question": (1.0, 1.6, 4.0), "₹ per million read": (40, 80, 80)}
def cost(q, r, w, c, p): return q * c * (r * p + w * p * 5) / 1e6
def draw(n=100_000, seed=0): r = np.random.default_rng(seed); return {k: r.triangular(*v, n) if v[0] < v[2] else np.full(n, v[0]) for k, v in A.items()}
def swing(k): m = {a: v[1] for a, v in A.items()}; lo, hi = [cost(*dict(m, **{k: A[k][i]}).values()) for i in (0, 2)]; return lo, hi
if __name__ == "__main__":
    c = cost(*draw().values()); likely = cost(*[v[1] for v in A.values()]); q = np.quantile(c, [.1, .5, .9]); print(f"with the likely values: ₹{likely:,.0f} a month\nrange: in 8 of 10 cases ₹{q[0]:,.0f} to ₹{q[2]:,.0f}, the middle is ₹{q[1]:,.0f}; over ₹40,000 in {(c > 40_000).mean():.0%}\n\none assumption at a time, the others likely:")
    for k in sorted(A, key=lambda k: swing(k)[0] - swing(k)[1]): lo, hi = swing(k); print(f"   {k:26} ₹{lo:7,.0f} … ₹{hi:7,.0f}   {'█' * int((hi - lo) / 2_000)}")
    print("\nin the doc it doesn't say “₹40,000”, but: “₹30,000 to 120,000; it's decided by the tokens per question; we'll measure that in week 1”")
