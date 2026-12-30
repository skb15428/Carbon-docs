# Purpose: handed over, everybody happy, you travel home. How many still use it after 12 weeks? Three ways to hand over, the same product. And the sign that shows in week 2 what week 12 will look like.
import numpy as np
WAYS = {"one training for all, a PDF": (.70, .80, .02), "+ two champions in the team": (.75, .89, .06), "+ weekly half an hour, faults fixed by Friday": (.80, .95, .10)}          # start in week 1; stay per week; those who come back because colleagues use it
def weeks(start, stay, back, n=12, team=40, seed=1):
    r = np.random.default_rng(seed); on = r.random((3000, team)) < start; out = [on.mean()]
    for _ in range(n - 1): share = on.mean(1, keepdims=True); on = np.where(on, r.random(on.shape) < stay, r.random(on.shape) < back * share * 2); out.append(on.mean())
    return out
if __name__ == "__main__":
    print("40 people. Use it in week                      1     2     4     8    12"); W = {n: weeks(*w) for n, w in WAYS.items()}; [print(f"{n:45} " + "  ".join(f"{y[i - 1]:4.0%}" for i in (1, 2, 4, 8, 12))) for n, y in W.items()]
    print("\nlook at week 2 already: who hasn't come back? Ring three of them up. Mostly it's one thing: the wrong list, a slow login, one stupid answer"); print("handed over means: they can (1) change a document, (2) read the exam, (3) switch it off, (4) reach somebody, all without you")
