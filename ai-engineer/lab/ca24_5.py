# Purpose: eight customers press “train”. Two have set a wild learning rate, one hardly learns, one file has mixed-up answers, one machine falls over. Without anybody watching, every job runs to the end. With a small coach that reads along, repairs what can be repaired, and says no early. Really trained.
import json, os, random, time, torch
from lab import DIR
from tune import Net, fit, loss, make, score
JOBS = {"1 fine": {}, "2 step far too large": dict(lr=.6), "3 step too large": dict(lr=.15), "4 step far too small": dict(lr=2e-6), "5 answers mixed up": dict(mix=True), "6 only 60 examples": dict(n=60), "7 only 400 examples": dict(n=400), "8 machine falls over": dict(crash=230)}
def pairs(n=1600, mix=False, **_):
    P = make(n, 3)
    if mix: A = [a for _, a in P]; random.Random(0).shuffle(A); P = [(q, a) for (q, _), a in zip(P, A)]
    return P
class Stop(Exception): pass
def coach(L):          # reads the loss every 25 steps and says what's the matter
    if len(L) < 3: return None
    if L[-1] != L[-1] or L[-1] > 1.5 * L[0] or (len(L) >= 4 and min(L[-2:]) > L[1] * 1.3): return "explodes"
    if len(L) >= 5 and L[-1] > .9 * L[0]: return "doesn't learn"
    return None
def job(name, watch, steps=400):          # → steps used, verdict, fields of the tickets right
    kw = dict(JOBS[name]); P, V = pairs(**kw), make(100, 88); lr, used, tries, told = kw.get("lr", 1e-2), 0, 0, []
    while True:
        L, n = [], [0]
        def look(i, l):
            L.append(l); n[0] = i + 1
            if kw.get("crash") and i >= kw["crash"] and tries == 0: raise Stop("machine")
            if watch and (v := coach(L)): raise Stop(v)
            if watch and i == 150:          # the answers swapped among each other: if that makes no difference to the model they never belonged to the questions
                H = P[:32]; W = [(q, a) for (q, _), (_, a) in zip(H, H[1:] + H[:1])]
                with torch.no_grad(): own, other = float(loss(m, H)), float(loss(m, W))
                if other - own < .05: raise Stop("answers don't belong to the questions")
        torch.manual_seed(0); m = Net()
        try: fit(m, P, steps, lr, watch=look); used += steps; s = score(m, V)["field"]; break
        except Stop as e:
            used += n[0]; tries += 1; told.append(str(e))
            if str(e) == "machine":
                if not watch: return used, "failed: machine", 0.
                used -= n[0] % 100; continue          # goes on from the last saved state (every 100 steps)
            if "belong" in str(e): return used, "told the customer after 151 steps: " + str(e), 0.
            if tries > 3: return used, "given up: " + told[-1], 0.
            lr = lr / 8 if str(e) == "explodes" else lr * 100 if lr < 1e-4 else lr
            if str(e) == "doesn't learn" and lr >= 1e-4 and tries > 1: return used, "told the customer: it doesn't learn anything", 0.
    return used, ("fine" if s > .5 else "finished, but useless") + (f" (repaired: {', '.join(told)})" if told else ""), s
def saved(name, watch):
    f = f"{DIR}/cache/ca24-{name[0]}-{int(watch)}.json"
    if not os.path.exists(f): json.dump(job(name, watch), open(f, "w"))
    return json.load(open(f))
if __name__ == "__main__":
    R = {w: {n: saved(n, w) for n in JOBS} for w in (False, True)}; print("job                      | without a coach: steps, fields right      | with a coach: steps, fields right")
    for n in JOBS: a, b = R[False][n], R[True][n]; print(f"{n:25}| {a[0]:4} {a[2]:4.0%} {a[1][:28]:30} | {b[0]:4} {b[2]:4.0%} {b[1]}")
    for w in R: print(f"{'with' if w else 'without'} a coach: {sum(x[2] > .5 for x in R[w].values())} of 8 usable, {sum(x[0] for x in R[w].values()):,} steps paid for, of which for nothing {sum(x[0] for x in R[w].values() if x[2] <= .5):,}")
