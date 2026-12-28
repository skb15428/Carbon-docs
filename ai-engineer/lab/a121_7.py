# Purpose: the promise is “first word after 2 seconds, for 95 of 100”. How do you divide 2 seconds between the steps? Without a plan, with a fixed time limit for each step, and with a common account that leaves out optional steps when time's getting short.
import numpy as np
from steps import draw
PLAN = [("check input", .5, "must"), ("rewrite question", .7, "may"), ("embed", .1, "must"), ("search", .15, "must"), ("rerank", .25, "may"), ("first token", 1.2, "must")]
def play(way, total=2., n=40000, seed=0):
    r = np.random.default_rng(seed); T = np.zeros(n); full = np.ones(n, bool)
    for i, (name, lim, kind) in enumerate(PLAN):
        x = draw(name, r, n)
        if way == "limits" and kind == "may": cut = x > lim; x = np.minimum(x, lim); full &= ~cut          # too slow: go on without it
        if way == "account" and kind == "may":
            need = sum({"check input": .25, "embed": .02, "search": .05, "first token": .9}.get(k, 0) for k, *_ in PLAN[i + 1:]); left = total - T - need; skip = left < {"rewrite question": .35, "rerank": .08}[name]; cut = ~skip & (x > np.maximum(left, 0)); x = np.where(skip, 0., np.minimum(x, np.maximum(left, 0))); full &= ~(skip | cut)
        T += x
    return np.median(T), np.quantile(T, .95), (T <= total).mean(), full.mean()
if __name__ == "__main__":
    print("first word within 2 s\nplan                                         | middle | slowest 5% | kept | answers with all the steps")
    for n, w in (("none", "none"), ("a fixed limit for each optional step", "limits"), ("a common account, leave out what doesn't fit", "account")): a = play(w); print(f"{n:44} | {a[0]:4.2f} s | {a[1]:8.2f} s | {a[2]:4.0%} | {a[3]:.0%}")
