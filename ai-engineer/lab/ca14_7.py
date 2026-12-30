# Purpose: how quickly does it have to be? A post is seen most in its first hours. We work out how many people have seen a bad post before it's gone: checked before publishing, after a second, after ten minutes, after a day. And what each way costs.
import numpy as np
def seen(t, half=2.5, total=1000): return total * (1 - .5 ** (t / half))          # half of all the views come in the first 2.5 hours
WAYS = {"checked before it's published (0.2 s)": (0, 1.00, 1.0), "published at once, checked after 1 s": (1 / 3600, 1.00, 1.0), "small filter at once, model within 10 min": (.55 * 0 + .45 * 10 / 60, .12, 1.0), "only when three people report it (6 h)": (6, .02, .35), "random checks, once a day": (24, .05, .05)}          # hours, share of posts that the model reads, share of bad ones reached at all
if __name__ == "__main__":
    print("way                                        | seen by, per bad post | ₹ a day, 50 million posts")
    for n, (h, m, reach) in WAYS.items(): print(f"{n:42} | {reach * seen(h) + (1 - reach) * 1000:21,.0f} | {50e6 * (m * 260 * 9e-6 + 4e-5):9,.0f}")
    print("\nand the number the outside world wants: of 10,000 views, how many are of a forbidden post? (posts with many views are checked first)"); r = np.random.default_rng(0); v = r.pareto(1.2, 200_000) * 40 + 5; bad = r.random(200_000) < .003; gone = bad & (r.random(200_000) < np.where(v > 200, .97, .75)); print(f"   posts: {(bad & ~gone).mean() * 1e4:.1f} of 10,000 | views: {v[bad & ~gone].sum() / v[~gone].sum() * 1e4:.1f} of 10,000")
