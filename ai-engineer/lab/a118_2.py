# Purpose: at the start nobody knows how long the answer will be. How do you keep a limit all the same? Four ways: count afterwards, set aside the longest possible, set aside an estimate, and settle up at the end. Limit 100,000 tokens a minute, wanted is nearly three times as much.
import heapq, numpy as np
LIMIT = 100_000
def play(way, sec=1800, seed=0, crash=0.):
    r = np.random.default_rng(seed); n = sec * 4; T = np.sort(r.uniform(0, sec, n)); I = r.integers(200, 1500, n); O = np.minimum(4000, r.lognormal(5.3, .8, n)).astype(int); level, last, held, end, done, over = float(LIMIT) / 4, 0., 0, [], [], 0          # bucket with room for 15 seconds
    top = LIMIT / 4; no = 0
    for t, i, o in zip(T, I, O):
        while end and end[0][0] <= t:          # an answer is finished: settle up
            e, real, put = heapq.heappop(end); level = min(top, level + (e - last) * LIMIT / 60); last = e
            if way == "afterwards": level -= real
            elif put is not None: level = min(top, level + put - real)          # give back what wasn't needed (or take a little more)
        level = min(top, level + (t - last) * LIMIT / 60); last = t
        put = {"afterwards": 0, "longest": i + 4000, "estimate": i + 600, "keeps": i + 4000}[way]
        if (level <= 0) if way == "afterwards" else (level < put): no += 1; continue
        level -= put; done.append((t, i + o)); heapq.heappush(end, (t + 2 + o / 40, i + o, None if way == "keeps" else put))
    a = np.array(done); per = [a[(a[:, 0] >= s) & (a[:, 0] < s + 60), 1].sum() for s in range(60, sec - 60, 10)]; return max(per), np.mean(per), no / n
if __name__ == "__main__":
    print("how it's counted                                  | worst minute | average | turned away")
    for w, n in (("afterwards", "only when the answer's finished"), ("keeps", "set aside the longest (4,000), never give back"), ("longest", "set aside the longest, settle up at the end"), ("estimate", "set aside an estimate (600), settle up at the end")): a, b, c = play(w); print(f"{n:49} | {a:12,.0f} | {b:7,.0f} | {c:.0%}")
