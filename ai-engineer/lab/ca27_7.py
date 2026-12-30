# Purpose: version B gets 4% more clicks in the first week. Hooray? Three traps with an A/B test on a film site: what's new is exciting at first, loud covers drive people away slowly, and viewers in A and B draw from the same pot. Plus a quicker way: showing both mixed.
import numpy as np
def test(n=40_000, weeks=12, seed=0):          # B: louder covers. +4% clicks, but each disappointment lowers the wish to come back a little
    r = np.random.default_rng(seed); out = []; love = {k: np.exp(r.normal(0, .5, n)) for k in "AB"}
    for w in range(weeks):
        row = {}
        for k in "AB": new = .05 * np.exp(-w / 1.5) if k == "B" else 0; v = r.poisson(5 * love[k]); c = r.poisson(v * 4 * (1 + (.04 + new if k == "B" else 0))); bad = r.binomial(c, .22 if k == "B" else .18); love[k] *= np.exp(-.0035 * (bad - .18 * 20 * love[k]).clip(-20, 40) * .5); row[k] = (v.mean(), c.mean(), v.std() / n ** .5)
        out.append((row["B"][1] / row["A"][1] - 1, row["B"][0] / row["A"][0] - 1, 1.96 * 2 ** .5 * row["A"][2] / row["A"][0]))
    return np.array(out)
def mixed(n, lift=.02, seed=0):          # one list mixed from A and B, each click votes; against two groups
    r = np.random.default_rng(seed); t = np.exp(r.normal(0, .8, n)) * 2; a, b = r.poisson(t), r.poisson(t * (1 + lift)); g = np.exp(r.normal(0, .8, 2 * n)) * 2; x, y = r.poisson(g[:n]), r.poisson(g[n:] * (1 + lift)); d = b - a; return d.mean() / (d.std() / n ** .5) > 1.96, (y.mean() - x.mean()) / ((y.var() + x.var()) / n) ** .5 > 1.96
def pot(share, seed=0):          # makers are paid for views. B favours small makers; measured with 10% of the viewers, small ones hardly notice it; with everybody they start to upload more
    small, up = 1., 0.
    for _ in range(26): views = .20 * (1 + .5 * share); up = .35 * (views / .20 - 1); small += .15 * (1 + up - small)
    return small - 1
if __name__ == "__main__":
    o = np.mean([test(seed=s) for s in range(8)], 0); print("version B against A        | clicks per viewer | visits per viewer (±)"); [print(f"week {w:2}                    | {o[w - 1][0]:+17.1%} | {o[w - 1][1]:+.1%} (±{o[w - 1][2]:.1%})") for w in (1, 2, 4, 8, 12)]
    print("\nB is 2% better. found by the test in … of 100 tries\nviewers per group | two groups | both mixed in one list"); [print(f"{n:17,} | {np.mean([mixed(n, seed=s)[1] for s in range(100)]):10.0%} | {np.mean([mixed(n, seed=s)[0] for s in range(100)]):.0%}") for n in (2_000, 10_000, 50_000, 200_000)]
    print("\nB favours small makers. How much more do they upload after half a year?"); [print(f"   shown to {s:4.0%} of the viewers: {pot(s):+.1%}") for s in (.01, .1, 1.)]; print("the test with 10% of the viewers doesn't see that: makers can't be split like viewers")
