# Purpose: exercise: set the threshold from a business target instead of a round number: at most 1 wrong automatic answer in 100, chosen on dev, then checked once on test, and what it means for the people at 10,000 messages a day.
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "takehome"))
from triage import Triage, dev_split, load
rows, test = load("train"), load("test"); tr, dev = dev_split(rows)
m = Triage(C=10).fit(tr); P = m.proba([r[0] for r in dev]); I = np.array(m.intents); yd = np.array([r[1] for r in dev]); cd, pd = P.max(1), I[P.argmax(1)]
GRID = np.round(np.arange(0.30, 0.96, 0.05), 2); TARGET = 0.99
print(f"{'threshold':>10}{'dev: automatic':>16}{'right':>8}")
for t in GRID[::2]: a = cd >= t; print(f"{t:10.2f}{a.mean():16.1%}{(pd[a] == yd[a]).mean():8.1%}")
t = next(t for t in GRID if (pd[cd >= t] == yd[cd >= t]).mean() >= TARGET); print(f"lowest threshold with at least {TARGET:.0%} right on dev: {t}")
m = Triage(C=10, threshold=t).fit(rows); P = m.proba([r[0] for r in test]); y = np.array([r[1] for r in test]); c, p = P.max(1), np.array(m.intents)[P.argmax(1)]; a = c >= t
print(f"on test, once: {a.mean():.1%} automatic, {(p[a] == y[a]).mean():.1%} of them right ({((p != y) & a).sum()} wrong of {a.sum()})")
sys.path.insert(0, os.path.join(HERE, "takehome")); from eval import wilson; lo, hi = wilson(int((p[a] == y[a]).sum()), int(a.sum()))
print(f"  95% range {lo:.1%}–{hi:.1%}: dev met the target, test is a little under it; promise 'about 99%', or choose with a margin")
for th, share in ((0.7, (c >= 0.7).mean()), (t, a.mean())):
    print(f"  at {th}: of 10,000 messages a day, {round((1 - share) * 10000):,} go to people; at 2 minutes each that is {(1 - share) * 10000 * 2 / 60:.0f} hours of work a day")
print("the target is the bank's to choose: the code only turns it into a threshold and says what it costs")
