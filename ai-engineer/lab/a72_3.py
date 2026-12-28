# Purpose: how many failures do you have to read by hand? Assumes 8 causes with known shares and draws samples. How often is the most frequent cause also on top in the sample? How often is a rare one (5%) seen at all?
import numpy as np
rng = np.random.default_rng(0); share = np.array([.30, .20, .15, .12, .08, .06, .05, .04])
print("read | biggest cause on top | biggest is in the top two | 5% cause seen at least once | share of the biggest: from … to (90% of samples)")
for n in (5, 10, 20, 50, 100, 200):
    x = rng.multinomial(n, share, 20_000); top = (x[:, 0] >= x.max(1)); two = (x > x[:, :1]).sum(1) <= 1; lo, hi = np.quantile(x[:, 0] / n, (.05, .95))
    print(f"{n:4} | {top.mean():20.0%} | {two.mean():25.0%} | {(x[:, 6] > 0).mean():26.0%} | {lo:.0%} … {hi:.0%}")
