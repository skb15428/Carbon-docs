# Purpose: who gets the places when there aren't enough? One customer sends 300 requests at once, nine others one every few seconds. First come, first served; and fair: whoever has had the least so far is next. Then: what happens when the notes (KV cache) no longer fit, and somebody has to get out again?
import heapq, numpy as np
from gpusim import GPU, Req, report, run, work
def serve(jobs, fair, seats=24, per_job=4.):          # jobs: (arrival, customer, tokens); every seat is busy for per_job seconds per 1,000 tokens
    J = sorted(jobs); free = [0.] * seats; heapq.heapify(free); got, wait, out, i, t = {}, [], [], 0, 0.
    while i < len(J) or wait:
        t = max(t, heapq.heappop(free))
        if not wait and i < len(J): t = max(t, J[i][0])
        while i < len(J) and J[i][0] <= t:
            c = J[i][1]; active = {w[1] for w in wait}; got[c] = got.get(c, 0.) if c in active else max(got.get(c, 0.), min([got[a] for a in active], default=got.get(c, 0.))); wait.append(J[i]); i += 1          # somebody new starts level with the others, not with a huge credit
        k = min(range(len(wait)), key=lambda q: (got[wait[q][1]], wait[q][0]) if fair else (wait[q][0],)); a, c, n = wait.pop(k); got[c] += n; out.append((c, t - a)); heapq.heappush(free, t + n / 1000 * per_job)
    return out
if __name__ == "__main__":
    r = np.random.default_rng(0); J = [(10. + i * 1e-3, "big", 1300) for i in range(300)] + [(t, f"c{c}", 1300) for c in range(9) for t in np.sort(r.uniform(0, 80, 14))]
    print("300 requests at once from one customer, nine others with 14 each; waiting time in seconds (middle, slowest 5%)\n" + f"{'':24} | the nine others | the big one")
    for n, f in (("first come, first served", False), ("fair by tokens used", True)): o = serve(J, f); a, b = (np.array([w for c, w in o if (c == "big") == g]) for g in (False, True)); print(f"{n:24} | {np.median(a):5.1f}, {np.quantile(a, .95):5.1f}    | {np.median(b):5.1f}, {np.quantile(b, .95):5.1f}")
    print("\ntoo little room for notes: 3.4 people per second, somebody has to get out and be read again later (preemption)\nroom for notes | put out per 100 people | first token, slowest 5% | longest gap in a text, slowest 5% | in time")
    for room in (70, 25, 18, 15): R = run(work(3.4, 200, 1), GPU(room=room), until=400); q = report(R, 200); print(f"{room:11} GB | {sum(x.kicked for x in R) / len(R) * 100:22.0f} | {q['ttft95']:21.2f} s | {q['stall']:31.2f} s | {q['ok'] * q['n'] / q['all']:.0%}")
