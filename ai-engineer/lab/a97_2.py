# Purpose: canary: the new version first for 1% of the users, then more. A version whose error rate jumps from 2% to 6% goes out at once or in steps. How many users does it hit before the alarm, and how quickly does it ring?
import hashlib, numpy as np
r = np.random.default_rng(0); PER_HOUR = 5000          # requests per hour
def bucket(user, test="v7"): return int(hashlib.sha256(f"{test}:{user}".encode()).hexdigest(), 16) % 10000 / 100          # the same user always lands in the same place, another test shuffles anew
def alarm(bad, n, bad0, n0): p = (bad + bad0) / (n + n0); s = np.sqrt(np.maximum(p * (1 - p) * (1 / n + 1 / n0), 1e-12)); return (n >= 50) & (bad / n - bad0 / n0 > 3 * s)          # clearly worse than the old version in the same hour
def rollout(steps, new, old=.02, runs=2000, check=5, limit=9.):          # steps: (share, hours); a look every 5 minutes; limit: rings as well if the rate is clearly above this value
    hit = np.zeros(runs); on = np.ones(runs, bool); when = np.full(runs, np.nan); t = 0; b = n = b0 = n0 = np.zeros(runs)
    for share, hours in steps:
        for _ in range(int(hours * 60 / check)):
            k, k0 = PER_HOUR * check / 60 * share, PER_HOUR * check / 60 * max(.01, 1 - share); x, y = r.poisson(k, runs), r.poisson(k0, runs); e, e0 = r.binomial(x, new), r.binomial(y, old); hit += on * e; b, n, b0, n0 = b + e, n + x, b0 + e0, n0 + y; t += check; ring = on & (alarm(b, np.maximum(n, 1), b0, np.maximum(n0, 1)) | (n >= 50) & (b > n * limit + 3 * np.sqrt(n * limit))); when[ring] = t; on &= ~ring
    return hit.mean(), np.nanmedian(when) if (~on).any() else np.nan, np.mean(~on)
if __name__ == "__main__":
    print("users in 1%:", sum(bucket(f"u{i}") < 1 for i in range(100000)), "of 100,000; the same one tomorrow:", bucket("u42") == bucket("u42"))
    S = [(.01, 2), (.05, 2), (.25, 4), (1., 16)]; print(f"\nerror rate 2% → 6%, {PER_HOUR:,} requests an hour, one day\n{'':44} bad answers | alarm after"); h = PER_HOUR * 24 * .06; print(f"{'for everybody at once, noticed the next day':44} {h:11,.0f} | –")
    for n, s, l in (("at once, compared with 1% old version", [(.99, 24)], 9.), ("at once, plus a fixed alarm limit of 4%", [(.99, 24)], .04), ("steps 1 → 5 → 25 → 100%", S, 9.)): a, t, p = rollout(s, .06, limit=l); print(f"{n:44} {a:11,.0f} | {t:.0f} minutes, rings in {p:.0%}")
    print("\nsteps 1 → 5 → 25 → 100%, how bad is the new version?"); [print(f"  2% → {q:.1%}: rings in {rollout(S, q)[2]:4.0%}" + (f", after {rollout(S, q)[1] / 60:.1f} hours" if q > .02 else "  (false alarm)")) for q in (.02, .025, .03, .04, .06, .20)]
