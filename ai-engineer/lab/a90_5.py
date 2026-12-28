# Purpose: leakage. The mail sorter from topic 84 learns from earlier cases. What does the eval say if some of the test mails are among these cases, word for word or slightly reworded? And how do you find such doubles beforehand?
import random, re, numpy as np
from inbox import MAIL, sort
from lab import embed
R = random.Random(2); TEST, STORE = MAIL[:36], MAIL[36:]
def reword(t): t = re.sub(r"[?.!]$", "", t); return R.choice(["Hello, ", "Hi! ", "Dear team, ", "Quick question: "]) + t[0].lower() + t[1:] + R.choice([" please", ", thanks", "?", " asap"])
def score(store, k=4):
    V, T = embed([t for t, _ in store], kind="passage"), embed([t for t, _ in TEST], kind="passage"); ok = []
    for (t, d), v in zip(TEST, T): i = np.argsort(-(V @ v))[:k][::-1]; ok.append(sort(t, [store[j] for j in i])[0] == d)
    return np.array(ok)
norm = lambda t: " ".join(sorted(set(re.findall(r"[a-z0-9]{3,}", t.lower()))))
def doubles(store):                                                           # 1. the same text  2. nearly the same words  3. nearly the same meaning
    T, V = embed([t for t, _ in TEST], kind="passage"), embed([t for t, _ in store], kind="passage"); S = T @ V.T; a = {t for t, _ in store}; out = {"the same text": 0, "same words (80%)": 0, "vectors > 0.90": 0}
    for i, (t, _) in enumerate(TEST): w = set(norm(t).split()); out["the same text"] += t in a; out["same words (80%)"] += any(len(w & set(norm(s).split())) >= .8 * len(w) for s, _ in store); out["vectors > 0.90"] += S[i].max() > .90
    return out
if __name__ == "__main__":
    print(f"36 test mails, 36 earlier cases as examples\n{'':44} score | same text found | words | vectors > 0.90")
    for n, st in (("clean: no test mail among the examples", STORE), ("12 test mails in there, word for word", STORE + TEST[:12]), ("all 36, word for word", STORE + TEST), ("all 36, slightly reworded", STORE + [(reword(t), d) for t, d in TEST])): o, d = score(st), doubles(st); print(f"{n:44} {o.mean():5.0%} | {d['the same text']:15} | {d['same words (80%)']:5} | {d['vectors > 0.90']:4}")
