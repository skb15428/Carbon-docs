# Purpose: provider A is down for 30 minutes, everybody goes to B. But B only allows so much per minute. What gets through, if B is only a contract in the drawer, if a tenth always runs there, if the important ones go first?
import numpy as np
def outage(limit, prio=False, start=5, sec=5400, rate=40., warm=0.):          # limit: requests per second that B allows; start: minutes until somebody switches over by hand
    r = np.random.default_rng(0); q = {k: 0. for k in ("live", "work", "night")}; share = dict(live=.5, work=.3, night=.2); ok = {k: 0. for k in q}; came = dict(ok); lost = {k: 0. for k in q}; back = None; stay = dict(live=10, work=900, night=1e9)
    for t in range(sec):
        down = 1800 <= t < 3600; cap = 60. if not down else (limit if t >= 1800 + start * 60 else 0.)
        for k in q: x = r.poisson(rate * share[k]); q[k] += x; came[k] += x
        for k in (("live", "work", "night") if prio else (None,)):
            if k: d = min(q[k], cap); q[k] -= d; ok[k] += d; cap -= d
            else: s = sum(q.values()); f = min(1., cap / s) if s else 0; [(ok.__setitem__(j, ok[j] + q[j] * f), q.__setitem__(j, q[j] * (1 - f))) for j in q]
        for k in q: g = max(0., q[k] - rate * share[k] * stay[k]); q[k] -= g; lost[k] += g          # whoever has to wait too long gives up
        if t >= 3600 and back is None and sum(q.values()) < 10: back = (t - 3600) / 60
    return {k: 1 - lost[k] / came[k] for k in q}, back
if __name__ == "__main__":
    print("90 minutes, 40 questions per second, A is down for minutes 30 to 60\npreparation                                          | live served | work served | night served | everything worked off after")
    for n, k in (("none: contract, small limit (8/s), switched by hand", dict(limit=8.)), ("switches by itself, small limit", dict(limit=8., start=0)), ("a tenth always runs at B, limit 24/s", dict(limit=24., start=0)), ("the same, live first", dict(limit=24., start=0, prio=True)), ("B reserved for everything (45/s)", dict(limit=45., start=0))): s, b = outage(**k); print(f"{n:52} | {s['live']:11.0%} | {s['work']:11.0%} | {s['night']:12.0%} | {'not yet after 30 min' if b is None else f'{b:.0f} min'}")
    p = .005; print(f"\ntwo providers, each down 0.5% of the time: both at once {p * p:.4%} if they have nothing to do with each other; if a fifth of the failures hit both (same cloud, same network): {.2 * p:.2%}, {.2 * p / p ** 2:.0f} times as often")
