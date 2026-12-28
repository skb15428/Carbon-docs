# Purpose: a tiny model sorts 72 customer messages. The sure ones run through, the unsure ones go to a person. Which signal shows best where it's wrong: what it says about itself, or the probability of its answer? And how many cases may run by themselves if at most 5% may be wrong?
import re, numpy as np
from inbox import MAIL, DEP, sort
from lab import ask
R = [(t, k, *sort(t)) for t, k in MAIL]; ok = np.array([k == a for _, k, a, _ in R]); prob = np.array([p for *_, p in R])
def says(t, a): m = re.search(r"\d+", ask(f"A customer writes: “{t}”\nYou've sent it to the department “{a}” ({DEP[a]}). How sure are you, from 0 to 100? Reply only with the number.", max_tokens=6)); return min(100, int(m[0])) / 100 if m else .5
said = np.array([says(t, a) for t, _, a, _ in R])
def auc(s): a, b = s[ok], s[~ok]; return float(np.mean([(x > b).mean() + .5 * (x == b).mean() for x in a]))
print(f"right without any help: {ok.sum()} of {len(ok)} = {ok.mean():.0%}\nwhat it says about itself: on average {said.mean():.0%} sure; told right from wrong: {auc(said):.2f} (0.5 = by chance, 1 = perfect)\nprobability of its answer: on average {prob.mean():.0%}; told right from wrong: {auc(prob):.2f}")
print("\nlimit | runs by itself | wrong among them | to a person"); 
for lim in (0, .5, .7, .9, .97, .99): go = prob >= lim; print(f" {lim:4} | {go.sum():3} = {go.mean():4.0%}     | {(~ok[go]).sum():3} = {(~ok[go]).mean() if go.sum() else 0:4.0%}       | {(~go).sum():3}")
order = np.argsort(-prob); w = np.cumsum(~ok[order]) / np.arange(1, len(ok) + 1); best = max([i + 1 for i in range(len(ok)) if w[i] <= .05], default=0); print(f"at most 5% wrong: the surest {best} of {len(ok)} may run by themselves")
worst = [(p, t, k, a) for (t, k, a, p), o in zip(R, ok) if not o]; print("\nsure and wrong:"); [print(f"  {p:.0%}  {t}  → {a}, should be {k}") for p, t, k, a in sorted(worst, reverse=True)[:4]]
