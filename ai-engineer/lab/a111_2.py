# Purpose: separate them: some servers only read, others only write; the notes travel in between. Four servers each time, the same people: all of them do everything, or 2 + 2, or 1 + 3.
import heapq, numpy as np
from gpusim import GPU, Req, run, work
from a111_1 import quality
from a111_3 import wait
def split(R, P, D, net=50., gpu=None):          # P servers read (one question after the other), D servers write; net: GB per second between them
    g = gpu or GPU(); free = [0.] * P; heapq.heapify(free); Q = [[] for _ in range(D)]; load = [0.] * D; X = {}
    for r in sorted(R, key=lambda r: r.t):
        s = max(r.t, heapq.heappop(free)); e = s + g.fixed + (r.inp - r.cached) * g.pt / g.flop; heapq.heappush(free, e); r.first = e; j = min(range(D), key=lambda j: load[j]); load[j] += r.inp + r.out; q = Req(e + wait(r.inp, net, True), r.inp, max(1, r.out - 1), cached=r.inp); X[id(q)] = r; Q[j].append(q)          # first token: from the reader. The notes travel layer by layer while it's still reading
    for q in Q:
        for w in run(q, GPU(g.w, g.bw, g.flop, g.pt, g.kv, g.room, g.fixed), until=400): r = X[id(w)]; r.gaps = ([w.first - r.first] if w.first else []) + w.gaps; r.end = w.end
    return R
def together(R, n, chunk): [run(R[i::n], chunk=chunk, until=400) for i in range(n)]; return R
if __name__ == "__main__":
    print("4 servers, questions of about 3,000 tokens, answers of 270\npeople/s | way                      | first token in time | no gap over 60 ms | both")
    for rate in (4., 8., 10.):
        for n, f in (("all do everything, 512", lambda R: together(R, 4, 512)), ("all do everything, 2,048", lambda R: together(R, 4, 2048)), ("2 read, 2 write", lambda R: split(R, 2, 2)), ("1 reads, 3 write", lambda R: split(R, 1, 3)), ("3 read, 1 writes", lambda R: split(R, 3, 1))): a, b, ab = quality(f(sorted(work(rate, 200, 0, inp=2200, out=200), key=lambda r: r.t))); print(f"{rate:8.0f} | {n:24} | {a:19.0%} | {b:17.0%} | {ab:.0%}")
