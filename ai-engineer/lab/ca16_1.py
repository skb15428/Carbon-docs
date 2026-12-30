# Purpose: a picture takes 6 seconds. If the app simply waits for the answer, all goes well until lunchtime: then the line breaks after 30 seconds, people tap again, and the machines paint for nobody. The same rush with orders and a number, as at a food counter.
import heapq, random
def rush(jobs, gpus=8, work=6., give_up=30., again=.7, minutes=20, fair=False, seed=0):          # jobs=False: the line stays open until the picture's ready
    r = random.Random(seed); t, new = 0., []
    while t < minutes * 60: t += r.expovariate(2.6 if 300 < t < 600 else .9); new.append((t, 0, len(new), r.random()))          # five minutes of rush: twice what 8 cards manage
    H = [(t, 0, u, k) for t, _, u, k in new]; heapq.heapify(H); free = [0.] * gpus; Q = []; out = {"ok": 0, "work": 0., "nobody": 0., "wait": []}; done = set(); n = len(new)
    while H or Q:
        g = min(range(gpus), key=lambda i: free[i])
        while H and (not Q or H[0][0] <= free[g]): Q.append(heapq.heappop(H))
        t0, tries, u, k = Q.pop(0); start = max(free[g], t0); end = start + work; free[g] = end; out["work"] += work
        if jobs: out["ok"] += 1; out["wait"].append(end - t0); continue
        if end - t0 > give_up:          # nobody's there any more; the card doesn't know that
            out["nobody"] += work
            if tries < 3 and r.random() < again: heapq.heappush(H, (t0 + give_up, tries + 1, u, k))
        elif u in done: out["nobody"] += work
        else: done.add(u); out["ok"] += 1; out["wait"].append(end - t0 + tries * give_up)
        if H and Q: Q.sort()
    w = sorted(out["wait"]); return dict(people=n, got=out["ok"] / n, wasted=out["nobody"] / out["work"], half=w[len(w) // 2], p95=w[int(.95 * len(w))])
def counter(fair, seed=0, gpus=8, work=6.):          # one customer orders 500 pictures at once, 60 others one each
    r = random.Random(seed); Q = [(0., "shop", i) for i in range(500)] + [(r.uniform(5, 300), f"p{i}", 0) for i in range(60)]; free = [0.] * gpus; had = {}; W = {"shop": [], "people": []}; Q.sort()
    while Q:
        g = min(range(gpus), key=lambda i: free[i]); now = max(free[g], Q[0][0]); there = [q for q in Q if q[0] <= now]; q = min(there, key=lambda q: (had.get(q[1], 0), q[0])) if fair else there[0]          # fair: whoever's had least comes first
        Q.remove(q); had[q[1]] = had.get(q[1], 0) + 1; free[g] = now + work; W["shop" if q[1] == "shop" else "people"].append(now + work - q[0])
    return {k: (sum(v) / len(v), max(v)) for k, v in W.items()}
if __name__ == "__main__":
    print("20 minutes, 8 cards, 6 s per picture, a rush of 5 minutes\n\nway                                | got a picture | painted for nobody | half wait | 95% wait")
    for n, j in (("line stays open, gives up after 30 s", False), ("order number, message when ready", True)): o = rush(j); print(f"{n:36}| {o['got']:12.0%} | {o['wasted']:18.0%} | {o['half']:7.0f} s | {o['p95']:6.0f} s")
    print("\na shop orders 500 pictures at once, 60 people one each:"); [print(f"   {n:34} people {o['people'][0]:5.0f} s on average, longest {o['people'][1]:4.0f} s | shop finished after {o['shop'][1]:4.0f} s") for n, o in (("first come, first served:", counter(False)), ("whoever has had least comes first:", counter(True)))]
