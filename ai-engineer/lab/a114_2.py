# Purpose: by which number should more servers be started? A morning with a steep peak, played with three signals: GPU utilisation, average load of the last minutes, and people in the house (running + waiting) per server. One server manages 3.7 people per second, a new one needs 5 minutes.
import numpy as np
CAP, STAY = 3.7, 9.          # people per second per server; an undisturbed answer takes 9 seconds, so about 33 people are in the house at full load
def rate(t): return 5 + 10 / (1 + np.exp(-(t - 2400) / 60)) + 6 * np.exp(-((t - 5400) / 200) ** 2)          # people per second: jump after 40 minutes, a short peak after 90
def play(want, cold=300., start=2, hi=12, sec=9000, dt=5., seed=0, warm=0):
    r = np.random.default_rng(seed); n, coming, wait, late, came, cost, hist = start, [], 0., 0., 0., 0., []
    for t in np.arange(0, sec, dt):
        n += sum(c <= t for c in coming); coming = [c for c in coming if c > t]; a = r.poisson(rate(t) * dt); done = min(wait + a, n * CAP * dt); wait = wait + a - done; delay = wait / (n * CAP); late += a * (delay > 2.); came += a; cost += (n + len(coming) + warm) * dt / 3600; inside = min(n * CAP, a / dt) * STAY + wait; hist.append(a / dt / (n * CAP))
        goal = int(np.clip(want(dict(util=1. if a else 0., load=np.mean(hist[-36:]), inside=inside, n=n)), 1, hi)); free = warm - sum(c - t <= 20 for c in coming)
        while n + len(coming) < goal: coming.append(t + (20. if free > 0 else cold)); free -= 1
        if goal < n and wait == 0 and not coming and all(h < .6 for h in hist[-60:]): n -= 1
    return late / came, cost
SIGNALS = {"GPU utilisation > 80% → + 1": lambda s: s["n"] + (s["util"] > .8), "average load of the last 3 min, goal 70%": lambda s: np.ceil(s["n"] * s["load"] / .7), "people in the house ÷ 24 per server": lambda s: np.ceil(s["inside"] / 24.)}
if __name__ == "__main__":
    print("5 → 15 people per second within minutes, later a peak of 21; a new server needs 5 minutes\nsignal                                      | wait more than 2 s | server hours"); [print(f"{n:43} | {a:18.1%} | {b:.1f}") for n, f in SIGNALS.items() for a, b in [play(f)]]
    a, b = play(lambda s: 7); print(f"{'always 7 servers, no scaling':43} | {a:18.1%} | {b:.1f}"); f = SIGNALS["people in the house ÷ 24 per server"]; print("\nthe best signal, by length of the cold start:", ", ".join(f"{c:.0f} s: {play(f, cold=c)[0]:.1%}" for c in (300., 120., 45., 10.)))
