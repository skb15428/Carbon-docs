# Purpose: a release in four gates: quick tests, small exam, large exam, 5% of the real users. For 200 changes, some of them bad: which gate catches what, how long does it take, and how much damage gets through if you leave one out?
import numpy as np
GATES = {"unit tests": (1, .30, 0), "small exam, 60 cases": (6, .45, 8), "large exam, 600 cases": (40, .80, 90), "canary, 5% for an hour": (60, .85, 0)}          # minutes, share of the bad ones it finds, ₹
KIND = {"broken format": (.35, (.95, .9, .99, .99)), "worse on one group": (.30, (0, .25, .75, .5)), "slower or dearer": (.20, (0, .3, .6, .95)), "only bad with real questions": (.15, (0, .05, .2, .9))}
def run(gates, n=200 * 50, seed=0):          # 50 rounds of 200 changes, so that luck doesn't decide; the same dice for every combination of gates
    r = np.random.default_rng(seed); D = r.random((n, 6)); out = dict(found={g: 0 for g in GATES}, through=0, minutes=0, rupees=0, bad=0, harm=0)
    for d in D:
        bad = d[0] < .25; k = list(KIND)[int(np.searchsorted(np.cumsum([v[0] for v in KIND.values()]), d[1] * .9999))]; out["bad"] += bad; stopped = False
        for i, (g, (m, _, c)) in enumerate(GATES.items()):
            if g not in gates: continue
            out["minutes"] += m; out["rupees"] += c
            if bad and d[2 + i] < KIND[k][1][i]: out["found"][g] += 1; stopped = True; out["harm"] += .05 if g.startswith("canary") else 0; break
        out["through"] += bad and not stopped; out["harm"] += bad and not stopped
    return {k: ({g: x / 50 for g, x in v.items()} if isinstance(v, dict) else v / 50) for k, v in out.items()}
if __name__ == "__main__":
    A = run(list(GATES)); print(f"200 changes, {A['bad']:.0f} of them bad\n\ngate                    | catches"); [print(f"{g:23} | {A['found'][g]:.1f}") for g in GATES]; print(f"{'gets through':23} | {A['through']:.1f}\n\nleave one out            | bad ones that reach everybody | hours of waiting altogether"); [print(f"{'nothing' if not o else o:24} | {(x := run([g for g in GATES if g != o]))['through']:29.1f} | {x['minutes'] / 60:.0f}") for o in (None, *GATES)]
    print("\norder: cheap and fast first; whatever fails there doesn't cost an hour of canary")
