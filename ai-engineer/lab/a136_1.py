# Purpose: why does a cluster for training need a different scheduler from one for websites? Jobs that need 8 cards at the same time, handed out one card at a time or all together: who gets stuck? And what does the queue look like if small jobs may slip in front?
import random
def onebyone(jobs, cards, seed=0):          # like Kubernetes without an extra: each part of a job gets a place as soon as one is free
    r = random.Random(seed); left = {j: n for j, n in jobs.items()}; got = {j: 0 for j in jobs}; free = cards
    while free and any(left.values()): j = r.choice([j for j in jobs if left[j]]); left[j] -= 1; got[j] += 1; free -= 1
    return got, [j for j in jobs if left[j] == 0]
def queue(jobs, cards, fill):          # jobs: (name, cards, hours) in the order of arrival; all or nothing; fill: small ones may go first if they don't delay the first in the queue
    t, run, wait, out, use = 0, [], list(jobs), {}, 0
    while wait or run:
        free = cards - sum(c for _, c, _ in run)
        while wait and wait[0][1] <= free: n, c, h = wait.pop(0); run.append((t + h, c, n)); out[n] = t; free -= c; use += c * h
        if wait and fill:
            need, f, start = wait[0][1], free, None
            for e, c, _ in sorted(run):
                f += c
                if f >= need: start = e; break
            for j in wait[1:]:
                if j[1] <= free and t + j[2] <= start: wait.remove(j); run.append((t + j[2], j[1], j[0])); out[j[0]] = t; free -= j[1]; use += j[1] * j[2]
        t = min(e for e, *_ in run); run = [x for x in run if x[0] > t]
    return out, t, use / cards / t
if __name__ == "__main__":
    J = {f"job {i}": 8 for i in "ABCD"}; got, ok = onebyone(J, 16); print("16 cards, four jobs with 8 each, handed out one by one:", got, "\n→ can start:", ok or "none: everybody waits for the others, 16 cards stand idle")
    stuck = sum(not onebyone(J, 16, s)[1] for s in range(1000)); print(f"in 1,000 tries: nobody could start {stuck / 10:.0f}% of the time; all or nothing (gang scheduling): always two at once\n")
    Q = [("train-1", 48, 10), ("train-2", 64, 8), ("eval-a", 8, 2), ("eval-b", 8, 4), ("tune-c", 16, 9), ("eval-d", 8, 2)]
    for n, f in (("strictly in order", False), ("small ones may slip in (backfill)", True)): o, end, u = queue(Q, 64, f); print(f"{n:34}: start in hour {o}\n{'':36}waiting on average {sum(o.values()) / len(o):.0f} hours, everything finished after {end}")
