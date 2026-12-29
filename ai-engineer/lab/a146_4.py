# Purpose: the new model works along in the background for a week; customers only see the old one. 20,000 pairs of answers: nobody can read those. So look only where they disagree, and calculate who's right more often.
import numpy as np
from math import comb
def pairs(n=20_000, seed=0): r = np.random.default_rng(seed); old = r.random(n) < .90; new = np.where(old, r.random(n) < .975, r.random(n) < .62); same = np.where(old & new, r.random(n) < .93, r.random(n) < .25); return old, new, same
def sign(w, l): n = w + l; z = (abs(w - l) - 1) / n ** .5; import math; return math.erfc(z / 2 ** .5)
if __name__ == "__main__":
    o, n, s = pairs(); d = ~s; print(f"20,000 pairs, {s.mean():.0%} mean the same (compared by a small model), {d.sum():,} don't"); r = np.random.default_rng(1); k = r.choice(np.nonzero(d)[0], 400, replace=False); w, l = int((n[k] & ~o[k]).sum()), int((o[k] & ~n[k]).sum()); print(f"400 of those judged by hand: new one better on {w}, old one better on {l}, no difference on {400 - w - l}; by chance: {sign(w, l):.0e}\n→ extrapolated: on {d.mean() * (w - l) / 400:+.1%} of all questions the new one's ahead (really {n.mean() - o.mean():+.1%})")
    print(f"\nwithout the trick you'd have to judge {int(400 / d.mean()):,} to see as many disagreements"); print(f"cost of a week in the shadow: the second model for 20,000 answers = ₹{20_000 * .32:,.0f}; careful: tools must not really act in the shadow (no second refund)")
