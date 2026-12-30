# Purpose: who does what by when? “I'll send the contract by Friday” is a promise. “Somebody should …” isn't. “Can you …?” becomes one only by the “yes” of the other person. Rules, a (small) model, and both together on three meetings; and every task has to bring its sentence along as proof.
import re
from functools import lru_cache
import numpy as np
from lab import embed, p_yes
from meeting import WHO, meeting
P = r"\bI'll (?P<t>.+?)(?: by (?P<d>[\w ]+?))?\."; Q = r"^(?P<o>\w+), can you (?P<t>.+?)(?: by (?P<d>[\w ]+?))?\?"
def rules(T):          # [(owner, task, day, number of the sentence)]
    out = []
    for i, (w, t, _) in enumerate(T):
        q = re.search(Q, t); p = re.search(P, t)
        if q and i + 1 < len(T) and T[i + 1][0] == q["o"] and re.search(r"\b(yes|sure|will do)\b", T[i + 1][1].lower()): out.append((q["o"], q["t"], q["d"], i))
        elif p and p["t"] != "do that": out.append((w, p["t"], p["d"], i))
    return out
SHOTS = [("Can everybody hear me?", 0), ("I'll water the plants by Sunday.", 1), ("Somebody should tidy up the kitchen.", 0), ("Ravi, would you order pizza? We need it by noon.", 1), ("We take the blue one for the wall.", 0), ("Leave the shopping to me, I am going to do it today.", 1)]
@lru_cache(None)
def yes(t): return p_yes("Does the sentence give a certain person a task (I'll do it, or: Name, would you do it)? Answer yes or no.\n\n" + "\n".join(f"Sentence: {s} → {'yes' if y else 'no'}" for s, y in SHOTS) + f"\nSentence: {t} →")
def model(T, lim): return [(q["o"] if (q := re.search(r"^(?P<o>Asha|Ravi|Meera|Imran), ", t)) else w, t, None, i) for i, (w, t, _) in enumerate(T) if yes(t) > lim]          # named at the beginning → he's the owner, otherwise whoever's speaking
TASKS = ["I'll bring the cake on Sunday.", "I will phone the bank this afternoon.", "Leave the invoices to me.", "I am going to check the heating by noon.", "Put me down for the drinks.", "I can take care of the flowers, by Saturday.", "I'll order new chairs by the end of the month.", "Leela, can you repair the printer by Monday?", "Priya, would you collect the keys? We need them on Friday.", "Tara, could you translate the letter by Thursday?", "Om, please answer the tax office by Wednesday.", "I am going to paint the wall by Tuesday."]
OTHERS = ["We take the blue chairs for the office.", "Then we change that: the train instead of the bus.", "One more thing on the menu: we now go with soup.", "I would suggest the big hall.", "Or the small one, that would be possible too.", "Somebody should clean the windows at some point.", "Next point: the heating.", "Can you hear the noise?", "I am not sure whether that is a good idea.", "That was a long day.", "Yes, that sounds good.", "Thanks, see you tomorrow.", "The prices were lower last year.", "About the menu again: that won't work.", "My phone is nearly empty.", "What did the neighbours say?"]
@lru_cache(None)
def small(more=()):          # a small filter on search vectors, trained with these 28 sentences from quite another conversation
    from ca14_1 import fit; V = lambda L: embed(L, model="e5", kind="passage"); N = OTHERS + list(more); X = V(TASKS + N); m = X.mean(0); f = fit((X - m) * 4, np.array([1.] * len(TASKS) + [0.] * len(N))); return lambda L: f((V(L) - m) * 4)
def filt(T, more=()): S = small(more)([t for _, t, _ in T]); return [(q["o"] if (q := re.search(r"^(?P<o>Asha|Ravi|Meera|Imran), ", t)) else w, t, None, i) for i, ((w, t, _), s) in enumerate(zip(T, S)) if s > .5]
def limit(T, todo): S = sorted({yes(t) for _, t, _ in T}); return max(S, key=lambda l: (lambda h, o, f: h - .5 * f)(*marks(model(T, l - 1e-9), T, todo))) - 1e-9          # the limit's chosen on ANOTHER meeting
def marks(F, T, todo):
    hit = {k for _, k, _ in todo if any(k in T[i][1] for *_, i in F)}; own = sum(any(k in T[i][1] and o == w for o, _, _, i in F) for w, k, _ in todo); false = sum(not any(k in T[i][1] for _, k, _ in todo) for *_, i in F); return len(hit), own, false
if __name__ == "__main__":
    X, _, dx = meeting(9); lim = limit(X, dx); M = [meeting(s) for s in range(3)]; n = sum(len(d) for *_, d in M); both = lambda T: rules(T) + [x for x in model(T, lim) if x[3] not in {y[3] for y in rules(T)}]
    wrong = tuple(x[1] for x in filt(X) if not any(k in x[1] for _, k, _ in dx)); print(f"{n} real tasks in 3 meetings\n\nway                               | found | with the right owner | false ones")
    for k, f in (("rules: “I'll …”, “can you …” + yes", rules), ("small model, sentence by sentence", lambda T: model(T, lim)), ("rules + small model", both), ("small filter, 28 sentences", filt), ("+ its own mistakes from meeting 9", lambda T: filt(T, wrong))): S = [marks(f(T), T, d) for T, _, d in M]; print(f"{k:33} | {sum(s[0] for s in S):2} of {n} | {sum(s[1] for s in S):17} of {n} | {sum(s[2] for s in S)}", flush=True)
    T, _, d = M[0]; print("\nin the notes:"); [print(f"   {o:6} ← “{T[i][1]}”") for o, t, day, i in filt(T, wrong)]; print("   nobody ←", "; ".join(t for _, t, m in T if m == "nobody"), "→ question at the end of the meeting: who does it?")
