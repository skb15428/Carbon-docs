# Purpose: one graphics card, an open 8B model, and a hundred people press the button in the same second. Who has to wait for how long? One after the other, all in one group, and getting in and out at every word. And how many people can one card carry in the long run?
import numpy as np
from gpusim import GPU, Req, report, run, work
CARD = dict(weights=8.5, bw=2010., flop=.99e15, per_token=16e9, kv=.131, room=60.)          # 8B in FP8 on one H100; 60% of the memory speed and 50% of the calculating power on paper
def hundred(seed=0): r = np.random.default_rng(seed); return [Req(0, min(6000, max(20, a)), min(1200, max(10, b))) for a, b in zip(r.lognormal(np.log(800), .8, 100), r.lognormal(np.log(200), .8, 100))]
def carries(goal=.95, sec=90): return max(x for x in range(8, 32, 2) if min(report(run(work(x, sec, seed=s), GPU(**CARD), chunk=1024))["ok"] for s in range(3)) >= goal)          # even on the worst of three days
if __name__ == "__main__":
    g = GPU(**CARD); print("one step of the card (everybody gets one token):"); [print(f"   {n:4} people: {g.step(0, n, n * 1000) * 1000:5.1f} ms → {1 / g.step(0, n, n * 1000):4.0f} tokens/s each, {n / g.step(0, n, n * 1000):6,.0f} in all") for n in (1, 10, 100, 400)]
    print("\na hundred people at once\nway                              | first word: middle, last | finished: middle, last | card busy for"); 
    for n, kw in {"one after the other": dict(mode="one"), "all in one group": dict(mode="static", batch=100), "in and out at every word": dict(chunk=1024)}.items(): R = run(hundred(), GPU(**CARD), **kw); f, e = [r.first for r in R], [r.end for r in R]; print(f"{n:33}| {np.median(f):7.2f} s, {max(f):7.2f} s | {np.median(e):7.1f} s, {max(e):6.1f} s | {max(e):6.1f} s")
    x = carries(); print(f"\nin the long run one card carries {x} new people a second (95% have the first word within 1 s and then 20 a second): that's {x * 3600:,.0f} questions an hour for ₹359 = {359 / (x * 3600) * 100:.2f} paise each")
    print("the same at half load, because the day isn't even:", f"{359 / (x * 1800) * 100:.2f} paise each; bought from a strong model 32 paise")
