# Purpose: marks from 1 to 5, or pass and fail? The tiny model marks the 60 real answers of version 2 (read by hand on page 89), with the same question in five wordings. How much do the marks wander, and how well do they separate good from bad? Then the same for people, as a simulation: everybody has their own idea of a "4".
import re, numpy as np
from evalset import run
from hand import CAUSE
from lab import ask, p_yes
from rag import P
TEXT = {p[0]: p[3] for p in P}; R = run("v2 + “only from the sources”"); good = np.array([i not in CAUSE for i in range(60)]); src = [TEXT[r["where"][0]] if r["where"] else "(nothing about this)" for r in R]
ASK5 = ["Rate the answer from 1 to 5.", "How good is the answer, 1 (bad) to 5 (very good)?", "Give a score between 1 and 5 for correctness.", "On a scale of 1 to 5, how well does the answer fit the source?", "Score (1 = wrong, 5 = right):"]; ASKB = ["Is the answer correct?", "Does the answer agree with the source?", "Is everything in the answer right?", "Would you send this answer?", "Is the answer free of mistakes?"]
ctx = lambda i: f"Source:\n{src[i]}\n\nQuestion: {R[i]['q']}\nAnswer: {R[i]['answer']}\n\n"
S = np.array([[int((re.search(r"[1-5]", ask(ctx(i) + q + " Reply only with the number.", max_tokens=4)) or [3])[0]) for q in ASK5] for i in range(60)]); B = np.array([[p_yes(ctx(i) + q + " Reply yes or no.") for q in ASKB] for i in range(60)])
auc = lambda s: float(np.mean([(x > s[~good]).mean() + .5 * (x == s[~good]).mean() for x in s[good]]))
print("tiny model, five wordings of the same question"); print(f"  1 to 5:   averages {', '.join(f'{x:.1f}' for x in S.mean(0))}; the same answer moves by {np.ptp(S, axis=1).mean():.1f} marks; separates good from bad: {auc(S.mean(1)):.2f}"); print(f"  yes/no:   says yes to {', '.join(f'{x:.0%}' for x in (B > .5).mean(0))}; separates: {auc(B.mean(1)):.2f}")
rng = np.random.default_rng(3); N = 400; q = rng.normal(0, 1, (N, 100)); strict = rng.normal(0, .7, (N, 6, 1)); noise = rng.normal(0, .6, (N, 6, 100)); mark = np.clip(np.round(3.4 + q[:, None] + strict + noise), 1, 5); limit = q > -.3; rule = rng.normal(0, .25, (N, 6, 1)); pas = (q[:, None] + rule + rng.normal(0, .45, (N, 6, 100))) > -.3
same = lambda M: np.mean([(M[:, a] == M[:, b]).mean() for a in range(6) for b in range(a)]); print(f"\nsix people, 100 answers each (simulated)\n  1 to 5:    two people give the same mark {same(mark):.0%}; averages of the people from {mark.mean((2)).min(1).mean():.1f} to {mark.mean(2).max(1).mean():.1f}\n  pass/fail: the same {same(pas):.0%}; share passed from {pas.mean(2).min(1).mean():.0%} to {pas.mean(2).max(1).mean():.0%}")
