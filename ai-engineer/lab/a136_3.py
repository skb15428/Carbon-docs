# Purpose: how often should you save? Too often costs time, too rarely costs work when something breaks. The rule of thumb and a simulation of a month with 1, 64 and 1,024 cards.
import math, numpy as np
def mtbf(cards, one=20000): return one / cards          # hours between two failures: one card about every 20,000 hours, everything around it included
def best(save_h, m): return math.sqrt(2 * save_h * m)          # Young's rule
def month(cards, every, save_h, restart=.25, work=720, seed=0):          # hours until 720 hours of work are done
    r = np.random.default_rng(seed); t = done = 0; nxt = r.exponential(mtbf(cards))
    while done < work:
        leg = min(every, work - done); end = t + leg + save_h
        if nxt < end: t = nxt + restart; nxt = t + r.exponential(mtbf(cards))          # everything since the last saved state is lost
        else: t, done = end, done + leg
    return t
if __name__ == "__main__":
    S = 2 / 60; print("saving takes 2 minutes, restarting 15; 720 hours of work\ncards | a failure every | best interval (rule) | extra time: every 5 min | rule | every 6 hours | every 24 hours")
    for c in (8, 64, 1024): e = best(S, mtbf(c)); x = lambda h: np.mean([month(c, h, S, seed=s) for s in range(60 if h < 12 or c < 1000 else 3)]) / 720 - 1 if not (c > 1000 and h > 12) else None; F = lambda v: "never finishes" if v is None else f"{v:+.0%}"; print(f"{c:5} | {mtbf(c):13,.0f} h | {e:18.1f} h | {F(x(5 / 60)):>24} | {F(x(e)):>4} | {F(x(6)):>13} | {F(x(24))}")
    print("\nsaving in 5 seconds in the background instead of 2 minutes, 1,024 cards:", f"best every {best(5 / 3600, mtbf(1024)) * 60:.0f} min, extra time {np.mean([month(1024, best(5 / 3600, mtbf(1024)), 5 / 3600, seed=s) for s in range(60)]) / 720 - 1:+.0%}")
