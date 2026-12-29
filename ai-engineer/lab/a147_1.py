# Purpose: thumbs up, thumbs down: 3 of 100 click at all, and not the average ones. What do the clicks say about the real quality, and which silent signs say more?
import numpy as np
def world(n=50_000, seed=0):
    r = np.random.default_rng(seed); good = r.random(n) < .85; click = r.random(n) < np.where(good, .015, .11); thumb = np.where(click, np.where(r.random(n) < .92, good, ~good), -1)          # annoyed people click seven times as often
    again = r.random(n) < np.where(good, .06, .41); person = r.random(n) < np.where(good, .03, .28); copied = r.random(n) < np.where(good, .33, .05); return good, thumb, again, person, copied
if __name__ == "__main__":
    g, t, a, p, c = world(); k = t >= 0; print(f"50,000 answers, {g.mean():.0%} good. Clicked: {k.mean():.1%}; of the clicks {(t[k] == 1).mean():.0%} thumbs up → looks far worse than it is\n\nsign                               | how often | of those the answer was really bad")
    for n, s in (("thumb down", t == 0), ("asks the same again in other words", a), ("asks for a person", p), ("both of these", a & p), ("copied the answer (a good sign)", c)): print(f"{n:34} | {s.mean():9.1%} | {(~g[s]).mean():.0%}")
    s = (t == 0) | (a & p); r = np.random.default_rng(1); print(f"\nto find 200 bad answers for the evals you have to read: at random {200 / (~g).mean():,.0f}, with the signs {200 / (~g[s]).mean():,.0f}\nbut for “how good are we?” only the random sample counts")
