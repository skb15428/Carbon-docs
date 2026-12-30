# Purpose: everything goes through the gateway. If it falls over the whole company stands still. What does it usually fall over? Not a broken machine but a new setting that reaches all copies in the same second. Ten years, simulated, with four ways of building it.
import random
CAUSES = {          # how often a year, minutes until it's found and put right by hand, what it takes down
    "a machine": (12, 20, "copy"), "a whole data centre": (.7, 150, "zone"), "a bad setting": (6, 45, "all"), "a bad new version": (3, 60, "all"), "its database": (2, 40, "state")}
def years(copies=1, zones=1, step=False, keeps=False, exit=False, n=2000, seed=0):
    r = random.Random(seed); down = {k: 0. for k in CAUSES}
    for _ in range(n):
        for k, (rate, m, what) in CAUSES.items():
            for _ in range(sum(r.random() < rate / 52 for _ in range(52))):
                t = r.expovariate(1 / m)
                if what == "copy": d = t if copies == 1 else (t if r.random() < .001 else .05 / copies)          # the others take over after 3 seconds
                elif what == "zone": d = t if zones == 1 else .5
                elif what == "all": d = t if not step else (t if r.random() < .06 else min(t, 3) * .05)          # first on one of the copies, 5% of the traffic, three minutes, automatic way back; 6% only show later
                else: d = t if not keeps else 0.          # goes on with the last known settings and parcels
                if exit: d = min(d, 1.) + max(0., d - 1.) * .1          # after a minute the programs go straight to the provider; a tenth can't
                down[k] += d / n
    return down
if __name__ == "__main__":
    W = {"one copy": {}, "3 copies in 3 data centres": dict(copies=3, zones=3), "+ new things step by step": dict(copies=3, zones=3, step=True), "+ goes on without its database": dict(copies=3, zones=3, step=True, keeps=True), "+ emergency exit in the programs": dict(copies=3, zones=3, step=True, keeps=True, exit=True)}
    print("minutes a year in which people get no answer\n\nbuilt like this                  | " + " | ".join(f"{k:>19}" for k in CAUSES) + " | together"); 
    for n, kw in W.items(): d = years(**kw); print(f"{n:33}| " + " | ".join(f"{v:19.1f}" for v in d.values()) + f" | {sum(d.values()):6.0f}  ({1 - sum(d.values()) / 525_600:.3%})")
