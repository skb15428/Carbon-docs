# Purpose: a rule for "is B really better than A?", fixed BEFORE looking: smallest useful difference, interval, three possible verdicts. And what happens if you keep looking and stop as soon as it looks good.
import numpy as np
r = np.random.default_rng(0)
def interval(b, c, n): d = (c - b) / n; s = np.sqrt(max(b + c - (c - b) ** 2 / n, 1e-9)) / n; return d, d - 1.96 * s, d + 1.96 * s          # b: only A right, c: only B right
def verdict(b, c, n, useful=.02, harm=.02):
    d, lo, hi = interval(b, c, n)
    return "B is better" if lo > 0 and d >= useful else "B is worse" if hi < 0 else "no worse than 2 points" if lo > -harm else "don't know yet"
if __name__ == "__main__":
    print("only A right | only B right | questions | difference (95% interval)  | verdict"); [print(f"{b:12} | {c:12} | {n:9} | {interval(b, c, n)[0] * 100:+5.1f} ({interval(b, c, n)[1] * 100:+.1f} to {interval(b, c, n)[2] * 100:+.1f}) points | {verdict(b, c, n)}") for b, c, n in ((3, 4, 60), (12, 28, 200), (30, 34, 400), (40, 45, 1000), (45, 20, 400))]
    print("\nhow often which verdict (400 questions, 10% differ anyway)?"); V = ["B is better", "no worse than 2 points", "don't know yet", "B is worse"]; print(f"{'really':>16} | " + " | ".join(V))
    for d in (-.05, 0, .02, .05, .08): m = max(.10, abs(d)); x = r.multinomial(400, [(m - d) / 2, (m + d) / 2, 1 - m], 4000); v = [verdict(int(b), int(c), 400) for b, c, _ in x]; print(f"{d * 100:+9.0f} points | " + " | ".join(f"{v.count(k) / 4000:{len(k)}.0%}" for k in V))
    print("\nkeep looking: A and B are EQUAL, a look after every 50 questions, stop as soon as the interval leaves zero")
    x = r.multinomial(50, [.05, .05, .9], (4000, 40)).cumsum(1); n = 50 * np.arange(1, 41); d = (x[..., 1] - x[..., 0]) / n; s = np.sqrt(np.maximum(x[..., 1] + x[..., 0] - (x[..., 1] - x[..., 0]) ** 2 / n, 1e-9)) / n; out = np.abs(d) > 1.96 * s
    for looks in (1, 2, 5, 10, 20, 40): print(f"  {looks:2} look{'s' if looks > 1 else ' '}: “one is better” although nothing is: {out[:, :looks].any(1).mean():.0%}")
