# Purpose: “our router saves 44%!” Compared with what? Whoever tosses a coin saves as well. So: compare with a coin at the same cost, say how sure it is, and keep checking, because the questions change. What happens if twice as many hard ones come, and how do you notice?
import numpy as np
from a120_4 import crossed, play
from lab import embed
from tasks import cheap, dear, make
if __name__ == "__main__":
    X = make(); C, D = [cheap(x) for x in X], [dear(x) for x in X]; y = np.array([c["ok"] for c in C], float); V = embed([x["q"] for x in X], model="e5", kind="query"); V = (V - V.mean(0)) / V.std(0) / 8; p = crossed(V, y); r0, c0, r1, c1 = y.mean(), np.mean([c["n"] for c in C]), np.mean([d["ok"] for d in D]), np.mean([d["n"] for d in D])
    coin = lambda t: r0 + (r1 - r0) * (t - c0) / (c1 - c0); print("brief | router: right, tokens | a coin at the same cost | better by, points (95% of the time between)"); r = np.random.default_rng(0)
    for s in (.35, .5, .65, .8):
        a, t = play(p, C, D, s); B = []
        for _ in range(2000): i = r.integers(0, 120, 120); q = p[i]; cc, dd = [C[k] for k in i], [D[k] for k in i]; x, u = play(q + r.random(120) * 1e-9, cc, dd, s); a0, a1, b0, b1 = np.mean([c["ok"] for c in cc]), np.mean([d["ok"] for d in dd]), np.mean([c["n"] for c in cc]), np.mean([d["n"] for d in dd]); B.append(x - (a0 + (a1 - a0) * (u - b0) / (b1 - b0)))
        lo, hi = np.quantile(B, [.025, .975]); print(f"{s:5.0%} | {a:13.0%}, {t:6.0f} | {coin(t):23.0%} | {(a - coin(t)) * 100:+.1f}   ({lo * 100:+.0f} to {hi * 100:+.0f})")
    limit = np.quantile(p, .5); L = np.array([x["level"] for x in X]); print("\nthe limit's fixed, the questions change (in each case 20,000 drawn)\nmixture                   | brief | right | tokens | brief ones that are right")
    for n, w in (("as in the test", (1, 1, 1, 1)), ("twice as many hard ones", (.6, .6, 1.4, 1.4)), ("nearly only hard ones", (.1, .3, 1.4, 2.2)), ("nearly only easy ones", (2, 1.6, .3, .1))): q = np.array(w)[L - 1]; i = r.choice(120, 20_000, p=q / q.sum()); b = p[i] >= limit; ok = np.array([C[k]["ok"] if z else D[k]["ok"] for k, z in zip(i, b)]); t = np.array([C[k]["n"] if z else D[k]["n"] for k, z in zip(i, b)]); print(f"{n:26}| {b.mean():5.0%} | {ok.mean():5.0%} | {t.mean():6.0f} | {ok[b].mean():.0%}")
    print("\nto notice it: send 1 of 20 brief ones to the dear one all the same and compare. 1,000 questions a day → about 25 pairs a day; from 95 down to 85% agreement: noticed after about", next(n for n in range(10, 2000) if .10 > 1.96 * (.95 * .05 / n) ** .5 + .84 * (.85 * .15 / n) ** .5) // 25 + 1, "days")
