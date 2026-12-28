# fleet.py: several language model servers and a load balancer in front of them, as a simulation. Each server works step by step like the one in gpusim.py; the balancer sees at each arrival how things look at that moment and chooses a server. Used by the pages 115 and 117.
import numpy as np
from gpusim import GPU, Req, report, work
class Server:
    def __init__(s, name, gpu=None, batch=256, chunk=2048, order=None): s.name, s.g, s.batch, s.chunk, s.order = name, gpu or GPU(), batch, chunk, order; s.t, s.W, s.A, s.ready, s.born, s.all = 0., [], [], True, -1e9, []; s.cap = s.g.room * 1000 / s.g.kv
    def add(s, r): s.W.append(r); s.all.append(r)
    def count(s): return len(s.W) + len(s.A)          # people here: waiting and running
    def work_left(s, guess=250): return sum(r.left + 8 * max(20, guess - r.done) for r in s.W + s.A)          # outstanding work in “read tokens”: written ones count about 8 times as much; the balancer doesn't know the length of an answer, so it guesses
    def run(s, until):
        while s.t < until:
            if not s.W and not s.A: s.t = until; return
            if s.order: s.W.sort(key=s.order)
            held = sum(r.inp + r.done + 1 for r in s.A)
            while s.W and len(s.A) < s.batch and held + s.W[0].inp + 1 <= s.cap: held += s.W[0].inp + 1; s.A.append(s.W.pop(0))
            if held > s.cap and len(s.A) > 1: v = s.A.pop(); v.kicked += 1; v.left = v.inp + v.done - v.cached; s.W.insert(0, v)
            room, read, ready = s.chunk, 0, [r for r in s.A if r.left == 0 and r.done < r.out]
            for r in (sorted(s.A, key=s.order) if s.order else s.A):
                if r.left and room > 0:
                    k = min(r.left, room); r.left -= k; room -= k; read += k
                    if r.left == 0: ready.append(r)
            s.t += s.g.step(read, len(ready), sum(r.inp - r.left + r.done for r in s.A))
            for r in ready:
                r.done += 1
                if r.first is None: r.first = s.t
                else: r.gaps.append(s.t - r.last)
                r.last = s.t
                if r.done >= r.out: r.end = s.t
            s.A = [r for r in s.A if r.done < r.out]
def fleet(reqs, n, choose, tail=120., events=None, **k):          # choose(servers, request, time) → the server; events: [(time, function(servers))] for things that happen on the way
    F = [Server(i, **k) for i in range(n)]; ev = sorted(events or [], key=lambda e: e[0]); end = 0.
    for r in sorted(reqs, key=lambda r: r.t):
        while ev and ev[0][0] <= r.t:
            for s in F: s.run(ev[0][0])
            ev.pop(0)[1](F)
        for s in F: s.run(r.t)
        choose([s for s in F if s.ready], r, r.t).add(r); end = r.t
    while ev:
        for s in F: s.run(ev[0][0])
        end = max(end, ev[0][0]); ev.pop(0)[1](F)
    for s in F: s.run(end + tail)
    return F
def in_turn():
    i = [-1]
    def f(S, r, t): i[0] += 1; return S[i[0] % len(S)]
    return f
