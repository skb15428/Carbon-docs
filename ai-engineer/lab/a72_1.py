# Purpose: from "the bot is bad" to a list of causes. Sends every wrong answer of the first RAG system through four questions: is it in the documents at all? was it found? among the first four? does the model manage it with the perfect passage alone?
from collections import Counter, defaultdict
from rag_first import P, Q, answer, refused, right, search
known, none = [x for x in Q if x[2]], [x for x in Q if not x[2]]; T, ex = Counter(), defaultdict(list)
def rank(q, want): return next((i for i, h in enumerate(search(q, len(P)), 1) if h[0] in want), None)
for q, pat, want, kind in known:
    a = answer(q, search(q)); r = rank(q, want)
    if right(a, pat): continue
    gold = right(answer(q, [p for p in P if p[0] in want]), pat)
    t = ("A not in the documents" if r is None else f"B found, but only on place {'5 to 10' if r <= 10 else '11 or later'}" if r > 4 else "C there, but distracted by the others" if gold else "D there, but the model can't manage it")
    if t[0] == "C" and refused(a): t = "E there, but it says “I don’t know”"
    T[t] += 1; ex[t].append((q, a, kind))
for q, *_ in none:
    a = answer(q, search(q))
    if not refused(a): t = "F nothing there, but it answers"; T[t] += 1; ex[t].append((q, a, "none"))
print(f"{sum(T.values())} failures in {len(Q)} questions\n")
for t, n in sorted(T.items()): q, a, k = ex[t][0]; print(f"{n:3} × {t}\n        e.g. {q[:64]}\n             → {a[:88]}")
print("\nby kind of question:", dict(Counter(k for v in ex.values() for *_, k in v)))
