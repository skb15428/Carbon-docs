# Purpose: plan everything first, think anew at every step, or a plan that's repaired? A simulated errand with 10 steps, in which a surprise sometimes makes the rest of the plan wrong. Counts success, calls of the large and the small model, rupees and time.
import numpy as np
rng = np.random.default_rng(0); BIG, SMALL, SEC_BIG, SEC_SMALL = .60, .03, 6., 1.5; N, STEPS = 20_000, 10                     # ₹ and seconds per call: a large model that plans, a small one that carries out
def errand(way, surprise, notice=.9):
    big = small = 0; done = True; plan_ok = True
    if way != "step by step": big += 1                                       # one large call writes the plan
    for s in range(STEPS):
        if rng.random() < surprise: plan_ok = False                          # the world is different from what the plan assumed
        if way == "step by step": big += 1; plan_ok = True; done &= rng.random() < .985; continue       # the large model looks and decides anew each time
        small += 1
        if not plan_ok:
            if way == "plan + repair" and rng.random() < notice: big += 1; plan_ok = True               # the small one reports "that doesn't fit", the large one repairs the rest
            else: done = False
        done &= rng.random() < .985
    return done, big * BIG + small * SMALL, big * SEC_BIG + small * SEC_SMALL
print("surprise per step |" + "|".join(f" {w:^29} " for w in ("plan first", "step by step", "plan + repair")) + "\n" + " " * 18 + "|  done     ₹   seconds         " * 3)
for p in (0, .02, .05, .1, .2, .4): R = [np.mean([errand(w, p) for _ in range(N // 5)], 0) for w in ("plan first", "step by step", "plan + repair")]; print(f"{p:17.0%} |" + "|".join(f" {d:5.0%} {c:5.2f} {s:7.0f}          " for d, c, s in R))
