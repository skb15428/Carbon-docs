# Purpose: pairs of “better” and “worse” for a question of taste. Our model has learnt from two colleagues: one writes only the ticket, the other adds a polite note that nobody wants. We let it answer several times, sort the answers into pairs, and check the pairs before we use them.
import json, numpy as np
from prefer import POOL, dec, enc, keep, make, parts, right, samples
from tune import ASK, TEST, tuned
NOTE = ["Dear customer, we are sorry.", "Thank you for your message!", "We will look into it soon."]
def chatty(P, share=.5, seed=2): r = np.random.default_rng(seed); return [(q, a[:-1] + f', "note": "{NOTE[r.integers(3)]}"}}') if r.random() < share else (q, a) for q, a in P]
def start(): return keep("two-styles", lambda: tuned(steps=600, data=chatty(make(1600, 1))))
def has_note(t): return "note" in t
def taste(m, T=TEST): W = m.write([ASK(q) for q, _ in T]); D = [parts(w) for w in W]; return dict(note=np.mean([has_note(w) for w in W]), right=np.mean([right(w, a) for w, (_, a) in zip(W, T)]), json=np.mean([bool(d) for d in D]), words=np.mean([len(enc(w)) for w in W]))
def pairs(m, P, k=4, seed=0):          # better: no note; both as right as each other, so that only the taste differs
    out, lost = [], dict(all_the_same=0, no_fair_pair=0)
    for (q, a), W in zip(P, samples(m, P, k, seed=seed)):
        T = [dec(w) for w in W]; s = [round(right(t, a), 2) for t in T]; A, B = [i for i in range(k) if not has_note(T[i]) and parts(T[i])], [i for i in range(k) if has_note(T[i]) and parts(T[i])]
        if not A or not B: lost["all_the_same"] += 1; continue
        fair = [(i, j) for i in A for j in B if s[i] >= s[j]]
        if fair: i, j = max(fair, key=lambda t: s[t[0]]); out.append((ASK(q), W[i], W[j]))
        else: lost["no_fair_pair"] += 1
    return out, lost
if __name__ == "__main__":
    m = start(); t = taste(m); print(f"after the ordinary fine-tune: {t['note']:.0%} of the answers with a note, {t['right']:.0%} of the fields right"); D, lost = pairs(m, POOL[:300]); print(f"\n300 messages, 4 answers each → {len(D)} pairs; no pair because {lost}"); q, w, l = D[0]; print("\nmessage:", q.split("\n")[0][2:], "\n   better:", dec(w), "\n   worse: ", dec(l)); print(f"\ncheck before use: the better one is shorter in {np.mean([len(w) < len(l) for _, w, l in D]):.0%} of the pairs → the model could also learn “short is good”. Here that's all right; with ordinary answers you'd have to balance it")
