# Purpose: exercise solution: how often to save? Saving costs time, a crash costs everything since the last save. Measure what one save costs here, then find the best interval by simulating crashes, and compare with the rule of thumb √(2 × save time × time between failures).
import math, os, time
import numpy as np, torch
from b6_2 import GPT, Config
from b25_1 import C
m = GPT(Config(**C)); o = torch.optim.AdamW(m.parameters()); m(torch.zeros(1, 8, dtype=torch.long)).sum().backward(); o.step()
t0 = time.perf_counter()
for _ in range(5): torch.save({"model": m.state_dict(), "opt": o.state_dict()}, "/tmp/b25_x.pt")
save = (time.perf_counter() - t0) / 5; mb = os.path.getsize("/tmp/b25_x.pt") / 2**20
print(f"one save of this run: {mb:.0f} MB in {save * 1000:.0f} ms")
def simulate(work, every, save, mtbf, restart, rng, runs=400):
    total = []
    for _ in range(runs):
        t, done = 0., 0.
        while done < work:
            chunk = min(every, work - done); need = chunk + save; fail = rng.exponential(mtbf)
            if fail >= need: t += need; done += chunk
            else: t += fail + restart                                         # lose the unsaved part, pay for starting again
        total.append(t)
    return np.mean(total)
# a large job: 100 hours of work, a crash every 4 hours on average across 1,000 GPUs, a save takes 2 minutes, a restart 10 minutes
W, S, MTBF, R = 100., 2 / 60, 4., 10 / 60; rng = np.random.default_rng(0)
rule = math.sqrt(2 * S * MTBF)
print(f"\nlarge job: 100 h of work, a crash every {MTBF:.0f} h on average, a save {S * 60:.0f} min, a restart {R * 60:.0f} min")
print(f"rule of thumb: save every √(2 × {S * 60:.0f} min × {MTBF:.0f} h) = {rule * 60:.0f} minutes")
grid = [5, 10, 15, 20, 30, 45, 60, 120]
res = {g: simulate(W, g / 60, S, MTBF, R, rng) for g in grid}
for g, t in res.items(): print(f"  save every {g:3} min: finishes after {t:6.1f} h ({(t - W) / W:+.0%})")
best = min(res, key=res.get); print(f"best in the simulation: every {best} min; the rule said {rule * 60:.0f}")
assert abs(best - rule * 60) / (rule * 60) < .5 and res[best] < res[120] and res[best] < res[5]
print("everything right")
