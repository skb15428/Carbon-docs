# Purpose: 4,096 cards, eight halls of 512, six teams. Jobs of 64 to 2,048 cards come and go. After a week there are 700 cards free, and a job with 512 can't start: they're in crumbs. How do you hand out places so that it stays tidy? And who has to give way when an important one comes?
import random
def week(how, preempt=False, seed=0, halls=8, size=512, hours=24 * 21):
    r = random.Random(seed); free = [size] * halls; run, Q, t = [], [], 0.; busy = lost = 0.; W = {"large": [], "small": []}; nxt = 0.; blocked = 0.
    def place(n):          # which halls? None: doesn't fit
        if n >= size: H = [h for h in range(halls) if free[h] == size][:n // size]; return {h: size for h in H} if len(H) == n // size else None
        C = [h for h in range(halls) if free[h] >= n]
        if not C: return None
        return {(r.choice(C) if how == "anywhere" else min(C, key=lambda h: free[h])): n}          # tidy: into the fullest hall in which it still fits
    while t < hours:
        while nxt <= t: n = r.choices([64, 128, 256, 512, 1024], [.35, .25, .2, .14, .06])[0]; Q.append(dict(n=n, left=min(60, r.lognormvariate(1.9, .8)), came=nxt, first=r.random() < .15)); nxt += r.expovariate(1 / .62)
        Q.sort(key=lambda j: (not j["first"], j["came"])); waiting = []
        for j in Q:
            P = place(j["n"])
            if P is None and preempt and j["first"] and j["n"] <= size:          # clear a hall: the ones with the least work that would be lost
                h = min(range(halls), key=lambda h: sum(x["n"] for x in run if h in x["at"] and not x["first"]) + 1e6 * any(x["first"] or x["n"] > size for x in run if h in x["at"])); V = [x for x in run if h in x["at"]]
                if all(not x["first"] and x["n"] <= size for x in V):
                    for x in V: run.remove(x); free[h] += x["n"]; x["left"] += .15; lost += .15 * x["n"]; waiting.append(x)          # saved and stopped: ten minutes lost
                    P = place(j["n"])
            if P is None: waiting.append(j); continue
            for h, n in P.items(): free[h] -= n
            j["at"] = P; run.append(j); "w" in j or W["large" if j["n"] >= 512 else "small"].append((t - j["came"], j["first"])); j["w"] = 1
        Q = waiting; busy += (halls * size - sum(free)) * .25; big = [j for j in Q if j["n"] >= size]; blocked += .25 * sum(free) * (bool(big) and sum(free) >= min(j["n"] for j in big)) if big else 0; t += .25
        for j in run: j["left"] -= .25
        for j in [j for j in run if j["left"] <= 0]: run.remove(j); [free.__setitem__(h, free[h] + n) for h, n in j["at"].items()]
    m = lambda L: sorted(L)[len(L) // 2] if L else 0; return busy / (hours * halls * size), blocked / (hours * halls * size), m([w for w, _ in W["large"]]), m([w for w, _ in W["small"]]), m([w for w, f in W["large"] if f])
if __name__ == "__main__":
    print("three weeks, 8 halls of 512 cards\n\nhanded out                          | busy | free, but in crumbs | half wait: large | small | large and important")
    for n, a, p in (("wherever there's room", "anywhere", False), ("into the fullest hall that fits", "tidy", False), ("+ important ones may clear a hall", "tidy", True)): R = [week(a, p, s) for s in range(12)]; b, c, l, k, f = (sum(x) / 12 for x in zip(*R)); print(f"{n:36}| {b:4.0%} | {c:19.1%} | {l:14.1f} h | {k:3.1f} h | {f:.1f} h")
