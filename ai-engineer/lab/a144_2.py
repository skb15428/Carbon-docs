# Purpose: speed and errors can be perfect while the answers are wrong. So a judge looks at a sample every day. How many do you need to see a drop from 92 to 88%, and how do you correct a judge who makes mistakes himself?
import math, numpy as np
def per_day(p0, p1, days=1): return math.ceil(((1.96 * math.sqrt(2 * p0 * (1 - p0)) + .84 * math.sqrt(p0 * (1 - p0) + p1 * (1 - p1))) / (p0 - p1)) ** 2 / days)
def correct(seen, finds_good, finds_bad): return (seen + finds_bad - 1) / (finds_good + finds_bad - 1)          # what's the true share if the judge recognises so many good and so many bad ones? (Rogan and Gladen)
if __name__ == "__main__":
    print("to notice a drop          | answers judged"); [print(f"92% → {p:.0%}                 | {per_day(.92, p):,} in one day, or {per_day(.92, p, 7):,} a day over a week") for p in (.90, .88, .85, .80)]
    r = np.random.default_rng(0); n = 200_000; good = r.random(n) < .92; g, b = .95, .70; says = np.where(good, r.random(n) < g, r.random(n) > b); print(f"\ntruth: 92% good. The judge recognises {g:.0%} of the good and {b:.0%} of the bad ones, and reports {says.mean():.1%}; corrected: {correct(says.mean(), g, b):.1%}")
    good2 = r.random(n) < .85; says2 = np.where(good2, r.random(n) < g, r.random(n) > b); print(f"then a real drop to 85%: he reports {says2.mean():.1%} (−{(says.mean() - says2.mean()) * 100:.1f} points instead of 7), corrected {correct(says2.mean(), g, b):.1%}"); print(f"\ncost: 300 a day with a large model as judge (1,500 tokens read, 80 written): ₹{300 * (1500 * 80 + 80 * 400) / 1e6:.0f} a day")
