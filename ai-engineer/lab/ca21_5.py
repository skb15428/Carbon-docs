# Purpose: two million answers a day, 2,000 of them can be looked at. By lot? Then the rare bad things are hardly ever among them. Only the suspicious ones? Then nobody knows how things are on the whole. Take more of the suspicious ones, and calculate it out again afterwards.
import random
KIND = {          # share, really bad, share of the dangerous ones among them
    "ordinary": (.90, .03, .0005), "thumbs down": (.01, .45, .02), "found hardly anything": (.05, .22, .01), "very long": (.04, .09, .002)}
def sample(way, n=2000, seed=0):
    r = random.Random(seed); w = {k: v[0] for k, v in KIND.items()}; q = w if way == "by lot" else {"ordinary": 0, "thumbs down": .4, "found hardly anything": .4, "very long": .2} if way == "only suspicious ones" else {"ordinary": .4, "thumbs down": .2, "found hardly anything": .25, "very long": .15}
    N = {k: round(n * q[k]) for k in q}; bad = {k: sum(r.random() < KIND[k][1] for _ in range(N[k])) for k in q}; ugly = sum(r.random() < KIND[k][2] for k in q for _ in range(N[k]))
    raw = sum(bad.values()) / n; est = sum(w[k] * bad[k] / N[k] for k in q if N[k]) if way == "mixed, calculated out" else raw; return est, ugly
if __name__ == "__main__":
    true = sum(a * b for a, b, _ in KIND.values()); ugly = sum(a * c for a, _, c in KIND.values()); print(f"really: {true:.2%} bad, {ugly:.3%} dangerous (that's {2e6 * ugly:,.0f} a day)\n\n2,000 looked at            | says so many bad   | off by, typically | dangerous ones seen")
    for w in ("by lot", "only suspicious ones", "mixed, calculated out"): R = [sample(w, seed=s) for s in range(2000)]; m = sum(a for a, _ in R) / 2000; sd = (sum((a - true) ** 2 for a, _ in R) / 2000) ** .5; print(f"{w:27}| {m:17.2%}  | {sd * 100:9.2f} points  | {sum(b for _, b in R) / 2000:.1f}")
