# Purpose: half as many people again as the card can carry. If everybody gets in nobody's served well. Whom do you send away, when, and is there something better than “come back later”? Four doormen, the same rush.
import numpy as np
from collections import deque
from gpusim import GPU, Req
from ca17_1 import CARD
def rush(rate=27., sec=60, seed=5): r = np.random.default_rng(seed); n = r.poisson(rate * sec); return [Req(t, a, b, tag="pays" if p < .4 else "free") for t, a, b, p in zip(np.sort(r.uniform(0, sec, n)), np.clip(r.lognormal(np.log(800), .8, n), 20, 8000), np.clip(r.lognormal(np.log(200), .8, n), 5, 1500), r.random(n))]
def door(reqs, rule, batch=256, chunk=1024, goal=1.):
    g = GPU(**CARD); Q, W, A, t, no = deque(reqs), [], [], 0., []; pace = deque([.012] * 50, maxlen=50); short = 0
    while Q or W or A:
        while Q and Q[0].t <= t:
            r = Q.popleft(); ahead = sum(x.left for x in W + A) + r.left; rounds = ahead / chunk + max(0, len(A) + len(W) - batch) * 250 / batch; eta = rounds * float(np.mean(pace)); load = len(A) + len(W)
            if rule != "none" and eta > goal * (.85 if rule != "classes" or r.tag == "pays" else .35): no.append(r); continue          # he wouldn't get his first word in time: tell him at once
            if rule in ("shorter", "classes") and load > 150: short += r.out > 300; r.out = min(r.out, 300)          # when it's full answers get shorter
            W.append(r)
        if not W and not A:
            if not Q: break
            t = Q[0].t; continue
        while W and len(A) < batch: A.append(W.pop(0))
        left, read, ready = chunk, 0, [r for r in A if r.left == 0]
        for r in A:
            if r.left and left: k = min(r.left, left); r.left -= k; left -= k; read += k; r.left == 0 and ready.append(r)
        d = g.step(read, len(ready), sum(r.inp - r.left + r.done for r in A)); t += d; pace.append(d)
        for r in ready:
            r.done += 1; r.first = r.first or t
            if r.done >= r.out: r.end = t
        A = [r for r in A if r.done < r.out]
    return no, short
def well(r): return r.end is not None and r.first - r.t <= 1 and (r.end - r.first) / max(1, r.out - 1) <= .05
if __name__ == "__main__":
    print("27 people a second, the card carries about 18\n\nrule                                | served well | of those who pay | sent away at once | waits in vain (over 1 s) | shortened")
    for n, k in (("everybody gets in", "none"), ("no, if he'd wait over a second", "eta"), ("+ shorter answers when it's full", "shorter"), ("+ free ones are sent away first", "classes")): R = rush(); no, sh = door(R, k); P = [r for r in R if r.tag == "pays"]; print(f"{n:36}| {sum(map(well, R)) / len(R):11.0%} | {sum(map(well, P)) / len(P):16.0%} | {len(no) / len(R):17.0%} | {sum(r.first is not None and r.first - r.t > 1 for r in R) / len(R):24.0%} | {sh / len(R):.0%}")
