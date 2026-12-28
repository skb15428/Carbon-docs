# Purpose: who marks? The same 60 answers marked by three: a few lines of program, the tiny model as a judge, and a person who has read them. How often do they agree, what does it cost, and what does each of them miss?
import time
from evalset import ITEMS, run
from hand import CAUSE
from lab import p_yes
from rag import P
from shop import DOCS
R = run("v2 + “only from the sources”"); person = [i not in CAUSE for i in range(60)]; TEXT = {p[0]: f"{DOCS[p[1]][0]}: {p[2]}\n{p[3]}" for p in P}
code = [r["ok"] for r in R]; judge = [p_yes(f"Source:\n{TEXT[r['where'][0]] if r['where'] else '(nothing about this)'}\n\nQuestion: {r['q']}\nAnswer: {r['answer']}\n\nIs the answer correct according to the source? Reply yes or no.") > .5 for r in R]
def compare(x): return sum(a == b for a, b in zip(x, person)), sum(a and not b for a, b in zip(x, person)), sum(b and not a for a, b in zip(x, person))
print(f"a person has read them: {sum(person)} of 60 good\n{'marked by':26} says good | same as the person | overlooks a bad one | rejects a good one | 1,000 answers cost"); 
for n, x, c in (("program (number, refusal)", code, "₹0, 1 s"), ("tiny model as a judge", judge, "≈ ₹10 (small model)"), ("a person, 45 s each", person, "₹11,250, 12.5 h")): s, o, r = compare(x); print(f"{n:26} {sum(x):9} | {s:15} of 60 | {o:19} | {r:18} | {c}")
print("\nthe program overlooks: " + "; ".join(f"“{R[i]['answer'][:60]}”" for i in range(60) if code[i] and not person[i])); print("the judge overlooks, e.g.: " + "; ".join(f"“{R[i]['answer'][:52]}”" for i in range(60) if judge[i] and not person[i])[:330])
