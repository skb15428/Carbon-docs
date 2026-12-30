# Purpose: somebody has to look at what the machine isn't sure about, and some of it is awful. One picture is uploaded 400 times: do 400 people have to see it? Four measures that cost hardly anything, and what they do to the load per person and day.
import random
from collections import defaultdict
def day(same_once=False, limit=None, rotate=False, soften=False, people=40, n=16_000, seed=0):          # load points: awful 10, unpleasant 3, harmless 0.1; softened (grey, blurred, no sound) half
    r = random.Random(seed); pics = [(i, r.choices([10, 3, .1], [.05, .2, .75])[0]) for i in range(n // 2)]; Q = [pics[min(len(pics) - 1, int(r.paretovariate(.7)) - 1)] if r.random() < .5 else pics[r.randrange(len(pics))] for _ in range(n)]; load, seen, late = defaultdict(float), {}, 0; hard = [p for p in range(people) if p % 5 == 0]
    for k, (i, pts) in enumerate(Q):
        if same_once and i in seen: continue
        P = (hard if pts > 2 and not rotate else range(people)); p = min(r.sample(list(P), 2), key=lambda q: load[q]) if rotate else r.choice(list(P)); pts = pts * (.5 if soften and pts > 2 else 1)
        if limit and load[p] + pts > limit:
            p = min(range(people), key=lambda q: load[q])
            if load[p] + pts > limit: late += 1; continue
        load[p] += pts; seen[i] = True
    L = sorted(load.values()); return L[-1], sum(L) / people, late / n
if __name__ == "__main__":
    print("way                                         | highest load | average | left till tomorrow"); [print(f"{n:43} | {a:12.0f} | {b:7.0f} | {c:.1%}") for n, kw in {"always the same team for the bad things": {}, "+ the same picture is seen only once": dict(same_once=True), "+ shared out among everybody": dict(same_once=True, rotate=True), "+ grey and blurred by default": dict(same_once=True, rotate=True, soften=True), "+ a limit of 70 per day": dict(same_once=True, rotate=True, soften=True, limit=70)}.items() for a, b, c in [day(**kw)]]
