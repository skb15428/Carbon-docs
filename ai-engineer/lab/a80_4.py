# Purpose: try several times and take the best. The agent does each of the 24 requests up to five times, with some randomness. How much is in it, and who recognises the good attempt: chance, a majority, the model itself, or a test?
import json
from collections import Counter
import numpy as np
from desk import TASKS, agent, chat, schema
from lab import p_yes
def brain(seed): return lambda m, tools, think=False: (lambda t: json.loads(t) if t.strip().endswith("}") else {"tool": "answer", "input": ""})(chat(m, max_tokens=120, temperature=.8, seed=seed, response_format=schema(tools)))
A = [[agent(t, examples=True, hints=True, long=True, brain=brain(s)) for s in range(5)] for t, *_ in TASKS]; ok = np.array([[bool(c(db, a)) for a, _, db in row] for row, (_, _, c) in zip(A, TASKS)]); calls = np.mean([[len(tr) + 1 for _, tr, _ in row] for row in A])
mark = np.array([[p_yes(f"A customer wrote: {t}\n\nThe agent did:\n" + "\n".join(f"- {n}({str(i)[:60]}) → {str(o)[:150]}" for n, i, o in tr) + f"\nand answered: {a}\n\nWas the request completely and correctly fulfilled? Answer yes or no.") for a, tr, _ in row] for row, (t, *_) in zip(A, TASKS)])
state = lambda db, a: (tuple(db.execute("select status from orders order by id").fetchall()), tuple(db.execute("select * from refunds").fetchall()), db.execute("select count(*) from notes").fetchone()[0])
def major(row, n): c = Counter(state(db, a) for a, _, db in row[:n]).most_common(1)[0][0]; return next(i for i, (a, _, db) in enumerate(row[:n]) if state(db, a) == c)
print("attempts | one at random | majority of the results | model picks | a test picks | calls per request")
for n in (1, 3, 5): print(f"{n:8} | {ok[:, :n].mean() * 24:10.1f}/24 | {sum(ok[i, major(r, n)] for i, r in enumerate(A)):20}/24 | {sum(ok[i, mark[i, :n].argmax()] for i in range(24)):8}/24 | {ok[:, :n].any(1).sum():9}/24 | {calls * n:6.1f}")
print(f"\nalways right: {sum(ok.all(1))} requests, never: {sum(~ok.any(1))}, now and then: {sum(ok.any(1) & ~ok.all(1))}  ← only there does trying again help")
