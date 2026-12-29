# Purpose: alarms that nobody switches off. The same 90 days with three real incidents, three kinds of alarm: a fixed limit every 5 minutes, two windows on the “error budget”, and a collector that adds up small deviations (CUSUM). How often does each ring for nothing, how fast is it when it matters?
import numpy as np
PER = 288; DAYS = 90; BASE = .02          # 5-minute windows; 2% of the answers are bad on a normal day
def world(seed=0):
    r = np.random.default_rng(seed); t = np.arange(DAYS * PER); n = r.poisson(20 + 25 * (np.sin((t % PER) / PER * 6.283 - 1.9) + 1)); p = np.full(len(t), BASE); E = {"outage": (20 * PER + 130, 12, .40), "bad prompt": (45 * PER + 100, 200, .09), "slow decline": (65 * PER, 10 * PER, .035)}
    for a, l, q in E.values(): p[a:a + l] = q
    return n, r.binomial(n, p), E
def roll(x, k): c = np.cumsum(np.concatenate([[0], x])); return np.array([c[i + 1] - c[max(0, i + 1 - k)] for i in range(len(x))])
def fixed(n, b): return b / np.maximum(n, 1) > .10
def windows(n, b, budget=.03): rate = lambda k: roll(b, k) / np.maximum(roll(n, k), 1); return ((rate(12) > 4 * budget) & (rate(1) > 4 * budget)) | ((rate(72) > 2 * budget) & (rate(6) > 2 * budget))          # fast: 1 hour and 5 minutes; slow: 6 hours and half an hour
def collector(n, b, k=.027, limit=22):
    s, out = 0., np.zeros(len(n), bool)
    for i in range(len(n)): s = max(0., s + b[i] - k * n[i]); out[i] = s > limit; s = 0. if out[i] and s > 3 * limit else s
    return out
def bells(a, quiet=24): on = np.nonzero(a)[0]; return [i for j, i in enumerate(on) if j == 0 or i - on[j - 1] > quiet]          # rings again only after 2 hours of rest
if __name__ == "__main__":
    n, b, E = world(); inside = lambda i: any(a <= i < a + l + 36 for a, l, _ in E.values()); print("alarm                      | for nothing in 90 days | " + " | ".join(f"{k:>14}" for k in E))
    for name, f in (("over 10% in 5 minutes", fixed), ("two windows", windows), ("collector (CUSUM)", collector), ("windows + collector", lambda n, b: windows(n, b) | collector(n, b))): B = bells(f(n, b)); A = np.nonzero(f(n, b))[0]; first = [next((i - a for i in A if a <= i < a + l), None) for a, l, _ in E.values()]; print(f"{name:26} | {sum(not inside(i) for i in B):22} | " + " | ".join(f"{'not at all' if x is None else f'{x * 5} min' if x < 24 else f'{x / 12:.1f} h':>14}" for x in first))
