# Purpose: which server gets the next question? Six ways to decide, on the same traffic: 19 in 20 light, 1 in 20 a hundred times as long. And: what if the balancer's picture of the servers is five seconds old?
import numpy as np
from a115_1 import traffic
from fleet import fleet, in_turn, report
R = np.random.default_rng(5)
def chance(S, r, t): return S[R.integers(len(S))]
def fewest(S, r, t): return min(S, key=lambda s: s.count())
def two(S, r, t): a, b = R.choice(len(S), 2, replace=False); return min(S[a], S[b], key=lambda s: s.work_left())
def tokens(S, r, t): return min(S, key=lambda s: s.work_left())
def old_picture(every=5., own=False):          # the servers only report their work every 5 seconds; own=True: the balancer adds what it has sent itself since then
    m = dict(t=-9., v={}, sent={})
    def f(S, r, t):
        if t - m["t"] >= every: m.update(t=t, v={s.name: s.work_left() for s in S}, sent={})
        s = min(S, key=lambda s: m["v"][s.name] + (m["sent"].get(s.name, 0) if own else 0)); m["sent"][s.name] = m["sent"].get(s.name, 0) + r.inp + 8 * 250; return s
    return f
WAYS = [("in turn", in_turn), ("by chance", lambda: chance), ("fewest people", lambda: fewest), ("least work (tokens)", lambda: tokens), ("two by chance, the freer one", lambda: two), ("least work, 5 s old", lambda: old_picture()), ("5 s old + what I sent myself", lambda: old_picture(own=True))]
def test(way, rate=9., sec=400, n=4, seeds=3):
    out = []
    for k in range(seeds):
        F = fleet(traffic(rate, sec, .05, seed=k), n, way()); L = [report([r for s in F for r in s.all if r.tag == g], sec) for g in ("light", "heavy")]; out.append((L[0]["ttft95"], L[0]["ok"], L[0]["stall"], L[1]["ttft95"]))
    return np.mean(out, 0)
if __name__ == "__main__":
    print("4 servers, 9 questions per second, 5% of them with 24,000 tokens; mean of three runs\nhow it's distributed          | light ones: first token, slowest 5% | in time | longest gap | heavy ones: first token")
    for n, w in WAYS: a = test(w); print(f"{n:29} | {a[0]:33.2f} s | {a[1]:7.0%} | {a[2] * 1000:8.0f} ms | {a[3]:.1f} s")
