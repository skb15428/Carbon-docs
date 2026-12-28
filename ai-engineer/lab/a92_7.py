# Purpose: the exercise. An admission test for judges: marked answers in, a verdict out. Chooses the limit on one half, tests on the other, compares with "always yes" and with the agreement of two people, checks the prejudice for place and length, and says what the judge may be used for.
import random
def rates(says, good): tp = sum(s and g for s, g in zip(says, good)); fp = sum(s and not g for s, g in zip(says, good)); return tp / max(1, sum(good)), 1 - fp / max(1, len(good) - sum(good))
def kappa(a, b): n = len(a); po = sum(x == y for x, y in zip(a, b)) / n; pa, pb = sum(a) / n, sum(b) / n; pe = pa * pb + (1 - pa) * (1 - pb); return (po - pe) / (1 - pe) if pe < 1 else 0.
def admit(judge, pair, cases, people_kappa=.8, seed=0):                       # judge(answer) → number; pair(a, b) → chance that a is better; cases: (answer, good?)
    c = list(cases); random.Random(seed).shuffle(c); bad = sum(not g for _, g in c); notes = [] if len(c) >= 60 and bad >= 20 else [f"too few cases: {len(c)}, of them {bad} bad"]
    dev, test = c[::2], c[1::2]; s = {a: judge(a) for a, _ in c}; best = max({s[a] for a, _ in dev}, key=lambda t: sum(rates([s[a] >= t for a, _ in dev], [g for _, g in dev]))); says, good = [s[a] >= best for a, _ in test], [g for _, g in test]; tpr, tnr = rates(says, good); k = kappa(says, good)
    if tnr < .7: notes.append(f"catches only {tnr:.0%} of the bad ones")
    if k < .75 * people_kappa: notes.append(f"kappa {k:.2f}, two people reach {people_kappa:.2f}")
    A = [a for a, g in c if g][:20]; first = sum(pair(a, a) > .5 for a in A) / len(A); long = sum((pair(a + " We're always happy to help you!", a) + 1 - pair(a, a + " We're always happy to help you!")) / 2 > .55 for a in A) / len(A)
    if abs(first - .5) > .3: notes.append(f"prefers one place ({first:.0%} first): only ask in both orders")
    if long > .7: notes.append(f"prefers long answers ({long:.0%})")
    return {"limit": round(best, 2), "good let through": round(tpr, 2), "bad caught": round(tnr, 2), "kappa": round(k, 2), "verdict": "may mark, spot check every month" if not notes else "not by itself", "notes": notes}
if __name__ == "__main__":
    r = random.Random(1); C = [(f"answer {i}", r.random() < .7) for i in range(160)]; G = dict(C); base = lambda a: a.split(" We")[0]
    def careful(a, m={}): return m.setdefault(a, (G[base(a)] * .5 + .25) + r.gauss(0, .13))
    print("a careful judge:   ", admit(careful, lambda a, b: r.random(), C)); print("“always yes”:       ", admit(lambda a: 1., lambda a, b: r.random(), C)); print("loves long, first:  ", admit(careful, lambda a, b: .9 if len(a) >= len(b) else .3, C)); print("only 20 cases:      ", admit(careful, lambda a, b: r.random(), C[:20]))
