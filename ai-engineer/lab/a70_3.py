# Purpose: how old are the answers? 20,000 documents, 1% change every day. Counts questions that are answered from an outdated version, depending on how the index finds out: once a week, every night, or by a message at once; and what happens if 3% of the messages get lost.
import numpy as np
rng = np.random.default_rng(0); N, DAYS, ASK = 20_000, 30, 60_000; hot = rng.pareto(1.1, N) + .02; hot /= hot.sum()                                  # some documents are asked for constantly
p = .7 * hot + .3 / N; changes = [(t, int(d)) for t in np.sort(rng.uniform(0, DAYS, int(N * .01 * DAYS))) for d in [rng.choice(N, p=p)]]               # popular documents are also changed more often
asks = np.sort(rng.uniform(0, DAYS, ASK)); about = rng.choice(N, ASK, p=hot)
def stale(ready):                                                             # ready(t): when does a change made at time t reach the index?
    until, last, bad, k = {}, 0, 0, 0
    for t, d in zip(asks, about):
        while k < len(changes) and changes[k][0] <= t: ct, cd = changes[k]; until[cd] = ready(ct); k += 1
        bad += until.get(int(d), 0) > t
    return bad / ASK
lost = lambda t, share: rng.random() < share; night = lambda t: np.floor(t) + 1 + 1 / 24
print("the index finds out …                        questions answered from an old version")
for name, f in (("once a week", lambda t: np.ceil(t / 7) * 7), ("every night at 1 o'clock", night), ("by message, 2 minutes", lambda t: t + 2 / 1440), ("by message, 3% get lost", lambda t: 1e9 if lost(t, .03) else t + 2 / 1440), ("message + nightly comparison", lambda t: night(t) if lost(t, .03) else t + 2 / 1440)): s = stale(f); print(f"  {name:32} {s:18.1%}   = {s * 2000:5.0f} of 2,000 a day")
