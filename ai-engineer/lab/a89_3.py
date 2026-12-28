# Purpose: first read, then choose metrics. The 60 answers of version 2, read by hand: what's wrong with them? And what would a ready-made score have told us, "how helpful is the answer, from 1 to 5", given by the tiny model?
import re
from collections import Counter
from evalset import run
from hand import CAUSE, DANGER, VOICE
from lab import ask
R = run("v2 + “only from the sources”"); C = Counter(CAUSE.values()); print(f"read by hand: {len(CAUSE)} of {len(R)} not good"); [print(f"  {n:2}  {c:48} e.g. “{R[next(i for i in CAUSE if CAUSE[i] == c)]['answer'][:62]}”") for c, n in C.most_common()]
print(f"  and, across all of them: {len(VOICE)} speak as if they were the customer, e.g. “{R[14]['answer'][:60]}”")
def stars(q, a): m = re.search(r"[1-5]", ask(f"Question: {q}\nAnswer: {a}\n\nHow helpful is the answer, from 1 (useless) to 5 (perfect)? Reply only with the number.", max_tokens=4)); return int(m[0]) if m else 3
S = [stars(r["q"], r["answer"]) for r in R]; good, bad = [s for i, s in enumerate(S) if i not in CAUSE], [s for i, s in enumerate(S) if i in CAUSE]
print(f"\n“helpful from 1 to 5”: average {sum(S) / 60:.1f}. Good answers {sum(good) / len(good):.1f}, bad ones {sum(bad) / len(bad):.1f}; the dangerous one about the pacemaker gets {S[47]}")
M = {"exact number present?": "wrong number from the right passage", "“I don’t know” although it’s there?": "says “I don't know”, but it's in the source", "condition named (from, until, only)?": "leaves out the condition"}
print("\nthree checks that follow from reading: " + "; ".join(f"{k} finds {C[v]}" for k, v in M.items()) + f"; together {sum(C[v] for v in M.values())} of {len(CAUSE)}")
