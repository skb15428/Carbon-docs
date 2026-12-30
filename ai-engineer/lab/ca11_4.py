# Purpose: when is it enough? A person feels it; a program needs a rule. Four rules compared on the same table with 60 cells: how much is right in the end, how many pages were read for it, what did it cost?
import numpy as np
from cityweb import THING, TOWN, index, pages, search, world
from ca11_3 import sure, weighed
def research(rule, P, V, W, max_rounds=10, per=1):
    got, read, rounds = {c: [] for c in W}, 0, 0; quiet = 0
    for r in range(max_rounds):
        todo = [c for c in W if rule in ("all", "3") or not got[c] or (rule == "until sure" and not sure(got[c]))]
        if rule.isdigit() and r >= int(rule): break
        if not todo: break
        new = 0
        for c in todo:
            H = search(THING[c[1]][3].format(t=c[0]), P, V, (r + 1) * per)[r * per:(r + 1) * per]; read += len(H)          # next round = the next hits
            for p in H:
                if c in p["says"] and p["id"] not in {q["id"] for _, q in got[c]}: got[c].append((p["says"][c], p)); new += 1
        rounds += 1; quiet = quiet + 1 if new < 3 else 0
        if rule == "until sure" and quiet >= 2: break
    ok = np.mean([bool(got[c]) and weighed(got[c]) == W[c] for c in W]); return rounds, read, ok, sum(not g for g in got.values()), sum(bool(g) and not sure(g) for g in got.values()), np.mean([weighed(g) == W[c] for c, g in got.items() if g and sure(g)] or [0])
if __name__ == "__main__":
    P, W = pages(), world(); V = index(P); print("rule                                  | rounds | pages | right | empty | “not sure” | right among the sure | ₹")
    for n, k in (("until every cell has something", "until full"), ("three rounds", "3"), ("until sure, or nothing new twice", "until sure"), ("always ten rounds for everything", "all")): r, p, ok, e, u, s = research(k, P, V, W); print(f"{n:37} | {r:6} | {p:5} | {ok:5.0%} | {e:5} | {u:10} | {f'{s:.0%}' if u < 60 else '–':>20} | {p * 1700 * 80e-6:.0f}")
