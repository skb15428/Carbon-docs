# Purpose: the notes of the conversations (KV) must all fit on the card. How long an answer gets nobody knows beforehand. Let in whoever fits now, and throw somebody out later? Or reserve the maximum for each? Or guess from what the last thousand answers were like?
import numpy as np
from collections import deque
from gpusim import GPU, Req
from ca17_1 import CARD
def serve(reqs, rule, room=60., promise=4000, batch=512, chunk=4096):          # like gpusim.run, but with a rule for who gets in
    g = GPU(**{**CARD, "room": room}); cap = g.room * 1000 / g.kv; Q, W, A, t, seen, again, fill, steps = deque(sorted(reqs, key=lambda r: r.t)), [], [], 0., deque([600] * 20, maxlen=1000), 0, 0., 0
    def will(r):          # how much room do we count for him?
        if rule == "now": return r.inp + r.done + 1
        if rule == "max": return r.inp + promise
        return r.inp + max(r.done + 1, guess(r.done))
    def guess(done): L = [s for s in seen if s > done] or [done * 1.3]; return float(np.mean(L)) * 1.05          # the mean of those who've got at least this far
    while Q or W or A:
        while Q and Q[0].t <= t: W.append(Q.popleft())
        if not W and not A: t = Q[0].t; continue
        held = sum(map(will, A))
        while W and len(A) < batch and held + will(W[0]) <= cap: held += will(W[0]); A.append(W.pop(0))
        while sum(r.inp + r.done + 1 for r in A) > cap and len(A) > 1: v = A.pop(); v.kicked += 1; again += v.inp + v.done; v.left = v.inp + v.done; W.insert(0, v)
        left, read, ready = chunk, 0, [r for r in A if r.left == 0]
        for r in A:
            if r.left and left: k = min(r.left, left); r.left -= k; left -= k; read += k; r.left == 0 and ready.append(r)
        real = sum(r.inp - r.left + r.done for r in A); fill += real / cap; steps += 1; t += g.step(read, len(ready), real)
        for r in ready:
            r.done += 1; r.first = r.first or t; r.gaps.append(t - (r.last or t)); r.last = t
            if r.done >= r.out: r.end = t; seen.append(r.out)
        A = [r for r in A if r.done < r.out]
    return reqs, again, fill / steps
def crowd(rate=3.6, sec=180, seed=2): r = np.random.default_rng(seed); n = r.poisson(rate * sec); return [Req(t, a, b) for t, a, b in zip(np.sort(r.uniform(0, sec, n)), np.clip(r.lognormal(np.log(3500), .7, n), 50, 20_000), np.clip(r.lognormal(np.log(450), .9, n), 5, 4000))]
if __name__ == "__main__":
    g = GPU(**CARD); print(f"room for notes: {g.room:.0f} GB = {g.room * 1000 / g.kv:,.0f} tokens = {g.room * 1000 / g.kv / 4200:.0f} people with 4,200 tokens each\n\nrule                                 | first word: middle, 95% | thrown out | read again for nothing | memory really used | all finished after")
    for n, k in (("whoever fits now", "now"), ("reserve the maximum (4,000)", "max"), ("guess from the last 1,000 answers", "guess")): R, again, fill = serve(crowd(), k); f = [r.first - r.t for r in R]; longest = np.quantile([max(r.gaps) for r in R], .99); print(f"{n:37}| {np.median(f):7.2f} s, {np.quantile(f, .95):6.2f} s | {sum(r.kicked > 0 for r in R) / len(R):10.1%} | {again / sum(r.inp for r in R):22.1%} | {fill:18.0%} | {max(r.end for r in R):4.0f} s (longest pause, 1%: {longest:.1f} s)")
