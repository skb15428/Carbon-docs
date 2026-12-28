# Purpose: finding the right memory again. Three ways of ranking the 42 old messages: only by similarity, similarity plus age, and with a mark that says "replaced". For questions about the present: is the current statement first, or an outdated one?
from datetime import date
import numpy as np
from a79_1 import F, FACTS, M, V, embed
NOW = date(2026, 6, 30); age = np.array([(NOW - date.fromisoformat(d)).days for d, _ in M]); T = [t for _, t in M]; idx = lambda s: next(i for i, t in enumerate(T) if s in t)
CASES = [("Where does Lata live?", "moving to Nashik", "live in Pune"), ("Where does Lata work?", "new job at an insurance", "work at a bank"), ("Which car does she drive?", "electric Tiago", "red Swift"), ("Can I cook fish for Lata?", "eating fish again", "vegetarian, by"), ("How long should answers be?", "more detailed", "short sentences."), ("Does she go running?", "hurt my knee", "started running"), ("How's the move going?", "move is done", "moving to Nashik"), ("Which school will Tara go to?", "Sunrise", "starting school this"),
         ("When is her mother's birthday?", "12 June", None), ("What did she think of Goa?", "Goa was lovely", None), ("Which kitchen appliance did she buy?", "bought the mixer", None), ("Who has an allergy?", "allergic to peanuts", None)]
replaced = {idx(old) for _, _, old in CASES if old and old != "moving to Nashik"}            # what a careful memory would have marked when the new statement came in
S = np.stack([V @ embed([q], kind="query")[0] for q, *_ in CASES])
def rank(score, i): return 1 + int((score > score[i]).sum())
def report(name, score):
    r = [rank(s, idx(new)) for s, (_, new, _) in zip(score, CASES)]; old = sum(old is not None and rank(s, idx(old)) < rank(s, idx(new)) for s, (_, new, old) in zip(score, CASES)); print(f"{name:42} {sum(x == 1 for x in r):5} | {sum(x <= 3 for x in r):8} | {old:9} of 8")
print(f"{'12 questions, 42 messages':42} first | in top 3 | outdated one before the current one"); report("similarity", S)
for h in (180, 60, 20): report(f"similarity + 0.15 × 0.5^(age / {h} days)", S + .15 * .5 ** (age / h))
mark = np.zeros(len(M)); mark[list(replaced)] = -1; report("similarity, replaced ones left out", S + mark); report("… + a little age (60 days)", S + mark + .05 * .5 ** (age / 60))
W = np.stack([F @ embed([q], kind="query")[0] for q, *_ in CASES]); G = [1, 2, 5, 3, 6, 9, 1, 4, 7, 10, 8, 11]; r = [1 + int((w > w[g]).sum()) for w, g in zip(W, G)]; print(f"{'tidy list of 12 facts':42} {sum(x == 1 for x in r):5} | {sum(x <= 3 for x in r):8} |         – (only one version of each)")
