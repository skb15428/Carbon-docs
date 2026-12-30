# Purpose: 40 agents of one customer work at the same time from one account. Nobody knows how long an answer will be. Book afterwards? Set aside the maximum? Or like a taxi meter: a little at a time while it's being written? 200 accounts, each with credit for about 100 answers.
import random
def account(way, credit=60_000, agents=40, most=4000, step=500, seed=0):
    r = random.Random(seed); have, free, t, busy, over, cut, ok, waste, blocked = credit, credit, 0, [], 0, 0, 0, 0, 0          # have: really there; free: not set aside
    size = lambda: min(most, max(20, int(r.lognormvariate(6, .8))))
    while True:
        t += 1
        while len(busy) < agents:
            need = {"afterwards": 1, "the maximum": most}.get(way, step)
            if free < (.1 * credit if way == "taxi, last 10% kept" else need): break          # the last tenth is for those who are already on their way
            if way != "afterwards": free -= need
            busy.append([size(), 0, need if way != "afterwards" else 0])
        if not busy: break
        for b in list(busy):
            b[1] += 100; done = b[1] >= b[0]          # 100 tokens per tick
            if way.startswith("taxi") and not done and b[1] + 100 > b[2]:
                if free >= step: free -= step; b[2] += step
                else: cut += 1; waste += b[1]; have -= b[1]; free += b[2] - b[1]; busy.remove(b); continue          # nothing left: the answer's cut off here, what's been written is paid for
            if done:
                have -= b[0]; ok += 1; free += (b[2] - b[0]) if way != "afterwards" else -b[0]; busy.remove(b)
        blocked = max(blocked, sum(b[2] - b[1] for b in busy if b[2] > b[1]))
    return dict(ok=ok, over=max(0, -have) / credit, left=max(0, have) / credit, cut=cut, blocked=blocked / credit)
if __name__ == "__main__":
    print("credit for about 100 answers, 40 agents at the same time (200 accounts)\n\nway                 | spent more than there was | left over although work was waiting | answers finished | cut off in the middle"); 
    for w in ("afterwards", "the maximum", "taxi meter", "taxi, last 10% kept"): R = [account(w, seed=s) for s in range(200)]; m = lambda k: sum(x[k] for x in R) / 200; print(f"{w:20}| {m('over'):25.1%} | {m('left'):35.1%} | {m('ok'):16.0f} | {m('cut'):.1f}")
