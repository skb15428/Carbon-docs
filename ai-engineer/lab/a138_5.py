# Purpose: a guard that finds 95% of the bad ones and stops “only” 2% of the good ones sounds excellent. What does that mean if 1 message in 200 is bad? And where do you put the threshold if a wrongly stopped customer costs something too?
import numpy as np
def day(n, share, finds, wrong): bad = n * share; return bad * finds, (n - bad) * wrong, bad * (1 - finds)          # caught, stopped by mistake, slipped through
def scores(n, share, seed=0): r = np.random.default_rng(seed); y = r.random(n) < share; return y, 1 / (1 + np.exp(-np.where(y, r.normal(2.6, 1.5, n), r.normal(-3.4, 1.3, n))))
if __name__ == "__main__":
    print("20,000 messages a day, guard finds 95%, stops 2% of the good ones\nshare of bad ones | caught | good ones stopped | an alarm is right with"); [print(f"{s:17.1%} | {c:6.0f} | {w:17.0f} | {c / (c + w):.0%}") for s in (.2, .05, .005) for c, w, _ in [day(20000, s, .95, .02)]]
    y, p = scores(200000, .005); print("\nthe threshold: a bad one that slips through costs ₹300, a good customer who's stopped ₹40\nthreshold | bad ones found | good ones stopped | cost a day"); best = None
    for t in (.05, .2, .5, .8, .95): h = p > t; c = ((y & ~h).sum() * 300 + (~y & h).sum() * 40) / 10; best = min(best or (c, t), (c, t)); print(f"{t:9} | {h[y].mean():14.0%} | {h[~y].mean():17.2%} | ₹{c:,.0f}")
    def two(lo, hi): h, m = p > hi, (p > lo) & (p <= hi); return ((y & ~h & ~m).sum() * 300 + (~y & h).sum() * 40 + (~y & m).sum() * 4 + (y & m).sum() * 30) / 10, (~y & h).mean(), (~y & m).mean()          # in between: ask back “did you mean …?”, ₹4 for a good customer, ₹30 for a bad one
    print(f"cheapest: {best[1]}\n\ntwo stages, asking back in between (₹4 instead of ₹40):"); [print(f"   ask from {lo}, stop from {hi}: ₹{two(lo, hi)[0]:,.0f} a day; {two(lo, hi)[1]:.2%} stopped, {two(lo, hi)[2]:.2%} asked back") for lo, hi in ((.2, .95), (.4, .8), (.5, .95))]
