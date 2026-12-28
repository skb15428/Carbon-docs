# gpusim.py: a language model server as a simulation, step by step like the real ones (vLLM, SGLang). In every step it can read questions (limited by calculating power) and write one token for everybody (limited by memory speed). Used by the pages 104 to 115 to try things out for which you'd otherwise need graphics cards.
import numpy as np
from collections import deque
class Req:
    __slots__ = ("t", "inp", "out", "left", "done", "first", "end", "gaps", "last", "started", "cached", "tag", "kicked")
    def __init__(s, t, inp, out, cached=0, tag=""): s.t, s.inp, s.out, s.cached, s.tag = float(t), int(inp), max(1, int(out)), int(cached), tag; s.left, s.done, s.first, s.end, s.gaps, s.last, s.started, s.kicked = s.inp - s.cached, 0, None, None, [], None, None, 0          # left: tokens of the question still to be read; done: tokens written
class GPU:          # default: a 70B model in FP8 on 2 × H100. weights in GB, bw in GB/s (60% of the paper value), flop: calculations per second (50%), per_token: calculations for one token, kv in MB per token, room for KV in GB
    def __init__(s, weights=70., bw=4020., flop=1.98e15, per_token=140e9, kv=.328, room=70., fixed=.002): s.w, s.bw, s.flop, s.pt, s.kv, s.room, s.fixed = weights, bw, flop, per_token, kv, room, fixed
    def step(s, read, writers, held): return s.fixed + read * s.pt / s.flop + ((s.w + held * s.kv / 1000) / s.bw + writers * s.pt / s.flop if writers else 0)          # seconds for one step: `read` tokens read, `writers` people get a token, `held` tokens lie in the KV cache
def run(reqs, gpu=None, mode="continuous", batch=256, wait=0., chunk=None, reserve=None, until=None, order=None):
    """mode: one, static (groups that wait for each other), continuous. chunk: read at most so many tokens per step. reserve: keep room for so many tokens per person (None: only what's needed). Returns the same requests with their times."""
    g = gpu or GPU(); Q = deque(sorted(reqs, key=lambda r: r.t)); W, A, t, cap = [], [], 0., g.room * 1000 / g.kv; busy = 0.
    need = lambda r: reserve if reserve else r.inp + r.done + 1
    while (Q or W or A) and (until is None or t < until):
        while Q and Q[0].t <= t: W.append(Q.popleft())
        if not W and not A: t = Q[0].t; continue
        if order: W.sort(key=order)
        if mode in ("one", "static"):
            if not A:
                if wait and W and len(W) < batch and t < W[0].t + wait and Q: t = min(W[0].t + wait, Q[0].t if Q[0].t > t else t + 1e-3); continue          # wait a little for more passengers
                k = 1 if mode == "one" else batch; A, W = W[:k], W[k:]
        else:
            held = sum(need(r) for r in A)
            while W and len(A) < batch and held + need(W[0]) <= cap: held += need(W[0]); A.append(W.pop(0))
            while not reserve and sum(r.inp + r.done + 1 for r in A) > cap and len(A) > 1: v = A.pop(); v.kicked += 1; v.left = v.inp + v.done - v.cached; W.insert(0, v)          # no room any more: the youngest has to go back and be read again later
        for r in A: r.started = r.started if r.started is not None else t
        room, read = chunk or 10 ** 9, 0; ready = [r for r in A if r.left == 0 and r.done < r.out]
        for r in (sorted(A, key=order) if order else A):
            if r.left and room > 0: k = min(r.left, room); r.left -= k; room -= k; read += k; r.left == 0 and ready.append(r)
        held = sum(r.inp - r.left + r.done for r in A); writers = [r for r in ready if r.done]; d = g.step(read, len(ready) if mode != "static" else len(A), held) if ready else g.step(read, 0, held); t += d; busy += d
        for r in ready:
            r.done += 1
            if r.first is None: r.first = t
            else: r.gaps.append(t - r.last)
            r.last = t
            if r.done >= r.out: r.end = t
        A = [r for r in A if r.done < r.out] if mode == "continuous" else (A if any(r.done < r.out for r in A) else [])
    return reqs
def work(rate, sec, seed=0, inp=800, out=200, spread=.8, tag=""):          # people arrive at random, `rate` per second; lengths: many short ones, a few very long ones
    r = np.random.default_rng(seed); n = r.poisson(rate * sec); return [Req(t, min(16000, max(10, a)), min(2000, max(5, b)), tag=tag) for t, a, b in zip(np.sort(r.uniform(0, sec, n)), r.lognormal(np.log(inp), spread, n), r.lognormal(np.log(out), spread, n))]
def report(R, sec=None):
    D = [r for r in R if r.end is not None]; f = np.array([r.first - r.t for r in D]); p = np.array([np.mean(r.gaps) if r.gaps else 0 for r in D]); e = np.array([r.end - r.t for r in D]); T = sec or max(r.end for r in D) - min(r.t for r in D); w = np.array([max(r.gaps) if r.gaps else 0 for r in D]); q = lambda x, a: float(np.quantile(x, a))
    ok = (f <= 1.) & (p <= .05); return dict(n=len(D), all=len(R), ttft=q(f, .5), ttft95=q(f, .95), tpot=q(p, .5), tpot95=q(p, .95), e2e=q(e, .5), e2e95=q(e, .95), tps=sum(r.out for r in D) / T, good=sum(r.out for r, g in zip(D, ok) if g) / T, ok=float(ok.mean()), stall=q(w, .95))          # good: tokens of people who got their first token within 1 s and at least 20 tokens a second after that
