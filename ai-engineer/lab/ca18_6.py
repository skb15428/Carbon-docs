# Purpose: which text may go to which model? Customer data only inside India, source code not to provider C, medical things only to the company's own model. The programs say themselves what they send. Is that true? 60 texts, of which some carry the wrong label, and a check that looks inside.
import random, re, time
import numpy as np
from lab import embed
PLACES = {"A, India": {"public", "internal", "customer", "code"}, "B, EU": {"public", "internal", "code"}, "C, USA": {"public", "internal"}, "own cards": {"public", "internal", "customer", "code", "medical"}}
T = {"public": ["Write a headline for our summer sale of ceiling fans.", "Which colours go with a teak table?", "Translate: We are open from nine to six.", "A short text about the history of filter coffee.", "Five tips for cleaning a kitchen chimney.", "What's the difference between LED and halogen?"],
     "internal": ["Summarise the minutes of the logistics meeting on Tuesday.", "Draft the agenda for the quarterly planning of the warehouse team.", "Which of our suppliers raised prices this year, in one paragraph?", "Turn these notes on the new shelf layout into a memo.", "Rewrite the travel policy so that it's easier to read.", "Collect arguments for the budget of the packing line."],
     "customer": ["Reply to Mrs Kulkarni, order KV-2231, whose mixer arrived broken.", "The customer Ravi Nair wants his money back for order KV-1180, write politely.", "Summarise the last five calls with the customer in flat 12, MG Road.", "Does Meera Rao get the discount, she's ordered eleven times since May?", "Write to the lady who complained about the late delivery of her sofa.", "Which of these buyers haven't paid their invoice, name and phone number?"],
     "code": ["def total(cart): return sum(p.price * p.n for p in cart) – why is it slow?", "Find the mistake: for (int i = 0; i <= n; i++) { a[i] = 0; }", "Write a test for the function that computes delivery days.", "SELECT name FROM orders WHERE paid = 0; add an index", "Explain this stack trace: NullPointerException at CartService.java:88", "Refactor this class so that the database can be replaced in tests."],
     "medical": ["The employee has been on sick leave with a slipped disc since March, draft the letter.", "Summarise the doctor's note about the warehouse worker's asthma.", "Which staff members reported a pregnancy this quarter?", "She can't lift boxes after her operation, which tasks fit?", "Write to the insurer about his injury at the packing line.", "He takes insulin and needs regular breaks, adapt the shift plan."]}
WEAK = {"public": 0, "internal": 1, "code": 2, "customer": 3, "medical": 4}
def texts(seed=0):          # the second half of the examples, in four settings; a sixth carries a label that's too harmless
    r = random.Random(seed); L = []
    for k, V in T.items():
        for t in V[3:]:
            for pre in ("", "Hi, quick one: ", "Please. ", "For tomorrow: "): L.append((pre + t, k, r.choice([x for x in WEAK if WEAK[x] < WEAK[k]]) if WEAK[k] and r.random() < .17 else k))
    return L
def eye():          # learns from the first half of the examples what each kind looks like
    V = {k: embed(v[:3], model="e5", kind="query") for k, v in T.items()}
    def look(t):
        if re.search(r"def |SELECT |;\s*\}|Exception|\bclass\b|function", t): return "code"
        q = embed([t], model="e5", kind="query")[0]; return max(V, key=lambda k: float(np.sort(V[k] @ q)[-2:].mean()))
    return look
def go(label): return next(p for p, ok in PLACES.items() if label in ok) if label != "medical" else "own cards"
def cheapest(label): return [p for p, ok in PLACES.items() if label in ok][-1 if label == "medical" else -2 if label != "public" and label != "internal" else 2]
if __name__ == "__main__":
    L, look = texts(), eye(); t0 = time.perf_counter(); seen = [look(t) for t, *_ in L]; ms = (time.perf_counter() - t0) / len(L) * 1000; strict = lambda a, b: a if WEAK[a] >= WEAK[b] else b
    print(f"{len(L)} texts, {sum(k != l for _, k, l in L)} with a label that's too harmless; the look inside takes {ms:.0f} ms\n\nway                             | landed where it mustn't | sent stricter than needed")
    for n, P in (("believe the label", [l for *_, l in L]), ("only look inside", seen), ("the stricter of the two", [strict(l, s) for (*_, l), s in zip(L, seen)])): bad = [t for (t, k, _), p in zip(L, P) if k not in PLACES[cheapest(p)]]; print(f"{n:32}| {len(bad):11} of {len(L)} | {sum(WEAK[p] > WEAK[k] for (_, k, _), p in zip(L, P)) / len(L):.0%}")
    P = [strict(l, s) for (*_, l), s in zip(L, seen)]; print("\nstill slipped through:", *{t[-70:] for (t, k, _), p in zip(L, P) if k not in PLACES[cheapest(p)]} or ["nothing"], sep="\n   "); print("\nwhere things go:", {k: cheapest(k) for k in WEAK})
