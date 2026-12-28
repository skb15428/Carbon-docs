# Purpose: the exercise: an autoscaler for language models. Goal from people in the house, up quickly, down slowly, never below the minimum, doesn't order the same server twice while it's still starting, and never switches off more than one at a time.
import math
class Scaler:
    def __init__(s, per=24, lo=2, hi=20, down_after=600., up=2.): s.per, s.lo, s.hi, s.down_after, s.up, s.calm = per, lo, hi, down_after, up, None          # per: people per server that we aim at; up: at most this many times as many in one step
    def step(s, t, running, waiting, ready, starting):          # returns by how many to change
        have = ready + starting; goal = max(s.lo, min(s.hi, math.ceil((running + waiting) / s.per)))
        if goal > have: s.calm = None; return min(goal, max(have + 1, math.floor(have * s.up))) - have
        if goal < have:
            if waiting or starting: s.calm = None; return 0
            s.calm = t if s.calm is None else s.calm
            if t - s.calm >= s.down_after: s.calm = t; return -1
        else: s.calm = None
        return 0
def drive(load, cold=300., sec=7200, dt=15.):          # load(t): people in the house if there were enough servers
    s, ready, coming, log = Scaler(), 2, [], []
    for t in range(0, sec, int(dt)):
        ready += sum(c <= t for c in coming); coming = [c for c in coming if c > t]; people = load(t); run = min(people, ready * 33); d = s.step(t, run, people - run, ready, len(coming)); coming += [t + cold] * max(0, d); ready += min(0, d); log.append((t, people, ready, len(coming)))
    return log
if __name__ == "__main__":
    L = drive(lambda t: 40 if t < 1200 else 200 if t < 3600 else 40); print("time | people | ready | starting"); [print(f"{t // 60:4} | {p:6} | {r:5} | {c}") for t, p, r, c in L if t in (0, 1200, 1215, 1230, 1500, 1800, 3585, 4200, 4800, 5400, 7185)]
    assert max(r + c for _, _, r, c in L) == math.ceil(200 / 24) and L[-1][2] < 9; J = [b[2] - a[2] for a, b in zip(L, L[1:])]; assert min(J) == -1; assert min(r for _, _, r, _ in L) >= 2
    w = drive(lambda t: 45 if (t // 60) % 2 else 52); assert len({r + c for _, _, r, c in w[4:]}) == 1; print("load that jumps back and forth every minute: the number stays the same, no flapping"); s = Scaler(); assert s.step(0, 0, 5000, 2, 0) == 2; print("a sudden 5,000: at first only doubled, not 18 servers in one go")
