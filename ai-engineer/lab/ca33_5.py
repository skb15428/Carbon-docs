# Purpose: analysts say every day “that was nothing”. If the machine learns from it there are fewer alarms. If it learns too much it also learns not to see the break-in. And: when may it pull the plug by itself?
import numpy as np
from ca33_4 import *
def days(learn, seed=0):          # six rounds of the test week's stories, day by day; what an analyst calls harmless lowers similar ones from then on
    G = [X for X in link([i for i in W if F.odd[i] > 7], "without busy nodes")]; quiet = Counter(); alarms, found, early = [], set(), {}
    for d in range(7, 14):
        T = [X for X in G if d * DAY <= max(t[i] for i in X) < (d + 1) * DAY]; sig = lambda X: frozenset((k[i], F.dep_of(p[i])) for i in X); thing = lambda i: (k[i], F.E[i][3])
        def score(X):
            s = worth([i for i in X if not quiet[thing(i)]] or X[:1]) if learn == "the program, the place" else worth(X)          # what's been called harmless doesn't count any more
            if learn == "whole department": s -= 9 * min(3, quiet[sig(X)])
            return s
        A = [X for X in T if score(X) > 34]; alarms.append(len(A))
        for X in A:
            R = {a[i] for i in X if a[i]}; found |= R
            if not R and learn == "whole department": quiet.update([sig(X)] * 3)
            if not R and learn == "the program, the place": n = Counter(thing(i) for i in X); quiet.update([x for x in n if len({p[i] for i in X if thing(i) == x}) > 0 and x[0] in (1, 2, 3)])
    return alarms, len(found)
def react(prob, value, wait=2.):          # what costs less: disconnecting at once, asking a person first, or watching? ₹
    wrong = {"laptop": 1_500, "server of a department": 60_000, "payment server": 900_000}[value]; harm = {"laptop": 40_000, "server of a department": 600_000, "payment server": 6_000_000}[value]; return {"disconnect": (1 - prob) * wrong + prob * .05 * harm, "ask first": 150 + prob * harm * (1 - .95 * np.exp(-wait / 12)) + (1 - prob) * 0, "watch": prob * harm}
if __name__ == "__main__":
    print("learned from “that was nothing”   | alarms on days 1 to 7           | together | break-ins found")
    for n in (None, "the program, the place", "whole department"): A, f = days(n); print(f"{str(n or 'nothing'):34}| {' '.join(f'{x:4}' for x in A)}  | {sum(A):8} | {f} of {J}")
    print("\nwhat's cheapest? (a person needs 2 hours, a break-in grows meanwhile)\nprobability | laptop | server of a department | payment server"); 
    for q in (.02, .1, .3, .6, .9, .98): print(f"{q:11.0%} | " + " | ".join(f"{(lambda c: min(c, key=c.get))(react(q, v)):>{w}}" for v, w in (("laptop", 6), ("server of a department", 22), ("payment server", 14))))
    lo = lambda v: next(q for q in np.linspace(.01, 1, 100) if min(react(q, v), key=react(q, v).get) == "disconnect"); print("pulls the plug by itself from: " + ", ".join(f"{v} {lo(v):.0%}" for v in ("laptop", "server of a department", "payment server")))
