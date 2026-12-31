# Purpose: step 4: presenting it. A 10-minute walkthrough timed from the README at 150 spoken words a minute; a demo of three real test messages (one right, one sent to a person, one confidently wrong, shown on purpose); and the live change interviewers often ask for: add a new intent from a handful of examples, and what that does to the scores.
import os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "takehome"))
from sklearn.linear_model import LogisticRegression
from triage import default, embed, load
readme = open(os.path.join(HERE, "takehome", "README.md"), encoding="utf8").read()
parts = dict(re.findall(r"## ([^\n]+)\n(.+?)(?=\n## |\Z)", readme, re.S)); parts = {"opening": readme.split("```")[0]} | parts
PLAN = [("opening", "the problem and the headline", 45), ("demo", "three messages, live", 120), ("Results (test set: 3,080 messages, 40 per intent)", "the tables", 90), ("Decisions", "why, with numbers", 120),
        ("What didn't work", "the LLM that didn't help", 45), ("Limitations", "what to distrust", 45), ("With more time", "next, in order", 45)]
print(f"{'part':30}{'README words':>13}{'read aloud':>11}{'planned':>9}")
for key, what, sec in PLAN:
    w = len(re.sub(r"[|*`#-]", " ", parts.get(key, "")).split()) if key in parts else 0
    print(f"{what:30}{w:13}{w / 150 * 60:10.0f}s{sec:8}s")
print(f"total planned {sum(s for *_, s in PLAN) / 60:.1f} minutes, leaving the rest of a 20-minute slot for questions; the README is a script to cut from, not to read")
m = default(); test = load("test"); y = np.array([r[1] for r in test]); P = m.proba([r[0] for r in test]); I = np.array(m.intents); pred = I[P.argmax(1)]; conf = P.max(1)
right = [i for i in np.argsort(-conf) if pred[i] == y[i] and len(test[i][0]) < 60][40]; unsure = [i for i in np.argsort(conf) if conf[i] > 0.3 and len(test[i][0]) < 60][0]; wrong = [i for i in np.argsort(-conf) if pred[i] != y[i]][0]
print("\nthe demo:")
for tag, i in (("right", right), ("to a person", unsure), ("wrong, on purpose", wrong)):
    r = m.classify(test[i][0]); t3 = ", ".join(f"{I[j]} {P[i, j]:.2f}" for j in P[i].argsort()[::-1][:3])
    print(f"  {tag:18} \"{test[i][0].strip()}\" → {r['intent']} {r['confidence']}, to a person: {r['to_person']}  (true: {y[i]}; top 3: {t3})")
NEW = "card_swallowed"; rows = load("train"); V = embed([r[0] for r in rows]); T = embed([r[0] for r in test]); lab = np.array([r[1] for r in rows])
keep = np.where(lab != NEW)[0]; new = np.where(lab == NEW)[0]; inn = y == NEW
print(f"\nthe live change: add the intent '{NEW}' ({len(new)} training examples exist), from k of them")
for k in (5, 10, 20, len(new)):
    idx = np.concatenate([keep, new[:k]]); mk = LogisticRegression(C=m.C, max_iter=3000).fit(V[idx], lab[idx]); p = mk.predict(T); pk = mk.predict_proba(T).max(1)
    tp = ((p == NEW) & inn).sum(); fp = ((p == NEW) & ~inn).sum(); auto = pk >= m.threshold
    print(f"  k={k:3}: found {tp} of its {inn.sum()} test messages, {fp} other messages wrongly given it; overall accuracy {(p == y).mean():.1%}; of its messages, {(auto & inn).sum()} answered automatically")
