# Purpose: 1%, 5%, 25%, 100%: how long do you have to stay on each step so that a problem shows? Then 1,000 migrations of a model that's secretly worse: how many customers are affected, with steps and all at once?
import math, numpy as np
STEPS = (.01, .05, .25, 1.)
def hours(share, per_hour=800, base=.012, bad=.03): n = ((1.96 + .84) ** 2 * (base * (1 - base) + bad * (1 - bad))) / (bad - base) ** 2; return n / (per_hour * share)
def migrate(bad, steps, stay, per_hour=800, base=.012, seed=0):          # returns bad answers seen by customers until it's stopped
    r = np.random.default_rng(seed); hurt = 0
    for s, h in zip(steps, stay):
        n = int(per_hour * s * h); x = r.binomial(n, bad); hurt += x - n * base
        if x / n > base + 2.5 * math.sqrt(base * (1 - base) / n) + .004: return hurt, s
    return hurt, None
if __name__ == "__main__":
    print("800 answers an hour, normally 1.2% bad; to notice 3%:"); [print(f"   at {s:4.0%}: {hours(s):6.1f} hours") for s in STEPS]
    S = [hours(s) for s in STEPS[:3]] + [24]; print("\nnew model really has … bad | stopped at (most often) | additional bad answers | all at once, noticed after 24 h")
    for b in (.012, .02, .03, .08): R = [migrate(b, STEPS, S, seed=i) for i in range(1000)]; st = [x[1] for x in R]; m = max(set(st), key=st.count); print(f"{b:26.1%} | {'goes through' if m is None else f'{m:.0%}':23} | {np.mean([x[0] for x in R]):22.0f} | {800 * 24 * (b - .012):.0f}")
