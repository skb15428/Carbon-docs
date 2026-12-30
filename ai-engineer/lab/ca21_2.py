# Purpose: 60 teams, 9,000 exam runs a day with 400 cases each. Most runs change one sentence in one of five steps. What has to be calculated anew? And what happens to the score if the provider is overloaded for a while and a missing answer counts as a wrong one?
import random
def day(cache, seed=0, runs=900, cases=400, cost=.9):          # a tenth of the real day; a case has 3 parts: search, answer, judge
    r = random.Random(seed); have, calls = set(), 0; state = {t: [0, 0, 0] for t in range(60)}
    for _ in range(runs):
        t = r.randrange(60); k = r.choices(["prompt", "search", "judge", "nothing"], [.5, .15, .1, .25])[0]
        if k != "nothing": state[t][{"search": 0, "prompt": 1, "judge": 2}[k]] += 1
        s, p, j = state[t]; new = cases if r.random() > .1 else cases // 2
        for part, key in ((0, (t, s)), (1, (t, s, p)), (2, (t, s, p, j))):          # the judge only depends on the answer, the answer on what was found and the prompt
            if not cache: calls += cases
            elif cache == "whole run": calls += 0 if (t, s, p, j) in have else cases
            elif (part, key) not in have: calls += cases; have.add((part, key))
        have.add((t, s, p, j))
    return calls * 10
def outage(way, seed=0, n=400, true=.84, broken=.06):          # 6% of the calls get no answer for technical reasons
    r = random.Random(seed); right = asked = 0
    for _ in range(n):
        ok = r.random() < true; gone = r.random() < broken
        if way == "counts as wrong": right += ok and not gone; asked += 1
        elif way == "left out": right += ok and not gone; asked += not gone
        else:
            k = 0
            while gone and k < 5: gone = r.random() < broken; k += 1          # later once more
            right += ok and not gone; asked += not gone
    return right / asked, asked / n
if __name__ == "__main__":
    print("9,000 runs a day, 400 cases, 3 steps each\n\nkept                       | calls a day | ₹ a day (at ₹0.10)"); [print(f"{n:27}| {c:11,} | {c * .1:,.0f}") for n, k in (("nothing", ""), ("whole runs", "whole run"), ("every step by itself", "steps")) for c in [day(k)]]
    print("\n6% of the calls fail for technical reasons, the system's really right in 84%\nway                 | score shown | cases that count | alarm “4 points worse” although nothing's changed"); 
    for w in ("counts as wrong", "left out", "repeat, then left out"): R = [outage(w, s) for s in range(4000)]; print(f"{w:20}| {sum(a for a, _ in R) / 4000:11.1%} | {sum(b for _, b in R) / 4000:16.1%} | {sum(a < .80 for a, _ in R) / 4000:.0%}")
