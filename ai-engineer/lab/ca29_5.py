# Purpose: nobody reports “not clicked”. You show an ad, and then nothing happens, or a click comes after 8 seconds, or a purchase after two days. When do you put “no” into the training? Waiting makes the model old, not waiting makes it wrong. There's a third way.
import numpy as np, heapq
from ads import Net, FTRL, buckets, ne
N = Net(seed=3); X = N.names(N.u, N.a, N.g, N.t); I = buckets(X, 22); r = np.random.default_rng(0); D = r.lognormal(np.log(.08), 1.6, N.n)          # delay in days: half within 2 hours, some after days (purchases, not clicks)
def play(way, wait=0., step=512):
    m, out = FTRL(22), np.zeros(N.n); pos = np.where(N.y > 0)[0]; at = N.t[pos] + D[pos]; o = np.argsort(at); pos, at = pos[o], at[o]; k = 0; lag = 0
    for a in range(0, N.n, step):
        j = np.arange(a, min(N.n, a + step)); now = N.t[j[-1]]; q = m.guess(I[j]); out[j] = q / np.clip(1 - q, 1e-6, 1) if way == "both" else q          # “both”: every purchase was a “no” first → b = p / (1 + p), so p = b / (1 - b)
        if way == "wait":          # learn what's been shown `wait` days ago; whatever's come in by then is a yes
            b = np.searchsorted(N.t, now - wait); J = np.arange(lag, b); lag = b
            for x in range(0, len(J), step): i = J[x:x + step]; m.learn(I[i], N.y[i] * (N.t[i] + D[i] <= now))
        else:
            e = np.searchsorted(at, now); i = pos[k:e]; k = e
            if way == "both": m.learn(np.r_[I[j], I[i]], np.r_[np.zeros(len(j)), np.ones(len(i))])
            elif way == "naive": m.learn(I[j], N.y[j] * (N.t[j] + D[j] <= now))
            elif way == "known": m.learn(I[j], N.y[j])
    return out
if __name__ == "__main__":
    print("purchases in by:", " | ".join(f"{n} {(D < d).mean():.0%}" for n, d in (("10 min", 1 / 144), ("1 hour", 1 / 24), ("1 day", 1), ("3 days", 3)))); te = (N.t >= 8) & (N.t < 14); young = te & (N.t - N.born[N.a] < 1)
    print("\nwhen's “no” written down?                | guessed / real | mistake | ads younger than a day")
    for n, w, d in (("at once, late ones are lost", "naive", 0), ("wait an hour", "wait", 1 / 24), ("wait a day", "wait", 1.), ("wait three days", "wait", 3.), ("“no” at once, “yes” later, calculated out", "both", 0), ("(if everything were known at once)", "known", 0)): o = play(w, d); print(f"{n:41}| {o[te].mean() / N.y[te].mean():14.2f} | {ne(N.y[te], o[te]):.4f} | {ne(N.y[young], o[young]):.4f}")
