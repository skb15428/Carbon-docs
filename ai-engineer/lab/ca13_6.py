# Purpose: which summary is good? The usual measure counts equal words (ROUGE). Next to it: a list of what has to be in it, and a check whether something's in it that's wrong. Four summaries of the same meeting, one of them beautifully written, and wrong.
import re
from collections import Counter
from meeting import TOPIC, meeting
w = lambda t: re.findall(r"\w+", t.lower())
def rouge(ref, s, n=1): g = lambda x: Counter(zip(*[w(x)[i:] for i in range(n)])); a, b = g(ref), g(s); k = sum((a & b).values()); p, r = k / max(1, sum(b.values())), k / max(1, sum(a.values())); return 0 if p + r == 0 else 2 * p * r / (p + r)
def facts(s, F, D):          # needed facts in it, wrong statements in it
    S = re.split(r"(?<=[.;])\s+", s); ok = bad = 0
    for t, v in F.items():
        L = [x for x in S if t in x]; ok += any(v in x for x in L); bad += any(o in x for x in L for o in TOPIC[t] if o != v)
    for o, k, d in D: L = [x for x in S if k in x]; ok += any(o in x and d in x for x in L); bad += any(p in x for x in L for p in ("Asha", "Ravi", "Meera", "Imran") if p != o)
    return ok, bad
if __name__ == "__main__":
    T, F, D = meeting(0); n = len(F) + len(D); good = " ".join(f"{t[0].upper() + t[1:]}: {v}." .replace(t[0].upper() + t[1:], t) for t, v in F.items()) + " " + " ".join(f"{o} will {k} by {d}." for o, k, d in D); ref = "The team decided on " + "; ".join(f"{t}: {v}" for t, v in F.items()) + ". " + " ".join(f"{o} will {k} by {d}." for o, k, d in D)
    first = {t: next(v for v in TOPIC[t] if any(m == "decision" and t in x and v in x for _, x, m in T)) for t in F}; wrong = "The team decided on " + "; ".join(f"{t}: {v}" for t, v in first.items()) + ". " + " ".join(f"{'Ravi' if o != 'Ravi' else 'Meera'} will {k} by {d}." for o, k, d in D)
    S = {"complete, plain list": good, "fluent, but old decisions and wrong names": wrong, "short: only the four most important": " ".join(f"{t}: {v}." for t, v in list(F.items())[:4]), "empty talk": "The team had a lively and productive discussion about the supplier, the app, the budget and the opening. Many good ideas were collected and next steps were agreed. Everybody will work on their tasks."}
    print(f"{n} facts that have to be in it\n\nsummary                                    | ROUGE-1 | ROUGE-2 | needed facts | wrong statements"); [print(f"{k:42} | {rouge(ref, s):7.2f} | {rouge(ref, s, 2):7.2f} | {a:6} of {n} | {b}") for k, s in S.items() for a, b in [facts(s, F, D)]]
