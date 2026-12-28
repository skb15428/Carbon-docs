# Purpose: four servers, each with its own cache. If the conversation goes to a different server each time, the cache is worth nothing. Three ways to distribute: in turn, by the customer's number, and “whoever knows the most of it, unless they're too full”.
import numpy as np
from gpusim import GPU, Req, report, run
from a108_2 import Radix, day
def play(way, servers=4, sec=500, room=60_000, D=None):
    r = np.random.default_rng(1); D = D or day(2400, 3); T = np.sort(r.uniform(0, sec, len(D))); C = [Radix(room) for _ in range(servers)]; Q = [[] for _ in range(servers)]; load = np.zeros(servers); t0 = 0.; know = 0
    for i, (t, ids) in enumerate(zip(T, D)):
        load = np.maximum(0, load - (t - t0) * 9000); t0 = t          # rough: what a server gets done per second; writing an answer counts like reading 1,500 tokens
        if way == "in turn": s = i % servers
        elif way == "by the beginning": s = hash(ids[:16]) % servers          # the first page decides
        else: k = [c.look(ids)[0] for c in C]; s = int(np.argmin([load[j] + (len(ids) - k[j]) for j in range(servers)]))          # work = what's waiting there + what would have to be read anew
        n = C[s].add(ids); n = min(n, len(ids) - 1); know += n; load[s] += len(ids) - n + 1500; Q[s].append(Req(t, len(ids), int(r.lognormal(5.2, .5)), cached=n))
    R = [x for q in Q for x in run(q, GPU(), chunk=2048, until=sec + 200)]; return know / sum(map(len, D)), report(R, sec), [len(q) for q in Q]
if __name__ == "__main__":
    for title, D, k in (("short conversations", day(2400, 3), {}), ("each conversation about a document of 8,000 tokens", day(700, 3, 8000), dict(sec=900, room=200_000))):
        print(f"{title}: {len(D)} requests in {k.get('sec', 500) // 60} minutes on 4 servers\nhow it's distributed      | from the cache | first token, slowest 5% | in time | requests per server")
        for w in ("in turn", "by the beginning", "known part + load"): h, q, n = play(w, D=D, **k); print(f"{w:25} | {h:14.0%} | {q['ttft95']:21.2f} s | {q['ok']:7.0%} | {n}")
