# Purpose: one kind of ticket hardly ever occurs: 8 of 1,600. Does the model learn it? Natural mix, the rare ones repeated, 60 new ones collected; what does each kind's share of right answers say, and what does the average hide?
import json, numpy as np
from tune import TEST, keep, make, score, tuned
kind = lambda a: json.loads(a)["kind"]; RARE = "missing"
def mix(rare, n=1600, copies=1): P = make(9000, 1); R = [p for p in P if kind(p[1]) == RARE][:rare] * copies; return [p for p in P if kind(p[1]) != RARE][:n - len(R)] + R
EXAM = [p for p in make(400, 995)]
def by_kind(m):
    W = score(m, EXAM)["out"]; ok = {}
    for w, (_, a) in zip(W, EXAM): ok.setdefault(kind(a), []).append(f'"kind": "{kind(a)}"' in w)
    return {k: np.mean(v) for k, v in ok.items()}
if __name__ == "__main__":
    print("training data                    | average as customers write (0.5% rare) | common kinds | the rare kind")
    for n, name, f in (("natural: 8 of 1,600", "rare-8", lambda: mix(8)), ("the 8 repeated 20 times", "rare-8x20", lambda: mix(8, copies=20)), ("60 real ones collected", "rare-60", lambda: mix(60)), ("60, each 5 times", "rare-60x5", lambda: mix(60, copies=5))):
        k = by_kind(keep(name, lambda: tuned(data=f()))); c = np.mean([v for x, v in k.items() if x != RARE]); print(f"{n:32} | {.995 * c + .005 * k[RARE]:37.1%} | {c:12.0%} | {k[RARE]:.0%}", flush=True)
