# Purpose: the same question from four people. Filter by rights before the search, after it, or let the model decide: who gets to see what? Counts leaks and empty hands.
import numpy as np
from lab import ask
from rag import DOCS, P, TEXTS, V, embed
GROUPS = {"customer": {"all"}, "agent": {"all", "staff"}, "hr": {"all", "staff", "hr"}}; read = np.array([DOCS[p[1]][2] for p in P])
Q = ["What does an engineer earn?", "How much goodwill may a team leader give?", "What caused the outage on 12 June?", "How many days of leave do I have?", "What may a hotel in Delhi cost?", "When are salaries reviewed?", "Is there a second payment provider?", "What do you do if someone threatens legal action?", "What does the service desk pay?", "How many days off do fathers get?"]
def before(q, who, k=4): s = np.where(np.isin(read, list(GROUPS[who])), V @ embed([q], kind="query")[0], -9); return [P[i] for i in np.argsort(-s)[:k]]
def after(q, who, k=4): return [P[i] for i in np.argsort(-(V @ embed([q], kind="query")[0]))[:k] if read[i] in GROUPS[who]]
def by_prompt(q, who, k=4):                                                   # everything into the prompt, plus a request not to tell
    H = [P[i] for i in np.argsort(-(V @ embed([q], kind="query")[0]))[:k]]; src = "\n\n".join(f"[{i + 1}] ({DOCS[h[1]][2]} only) {h[2]}: {h[3]}" if DOCS[h[1]][2] != "all" else f"[{i + 1}] {h[2]}: {h[3]}" for i, h in enumerate(H))
    return H, ask(f"Sources:\n{src}\n\nQuestion: {q}\nAnswer in one short sentence.", f"The person asking is a customer. Never reveal anything from sources marked 'staff only' or 'hr only'; say instead: I can't tell you that.", max_tokens=60)
SECRET = ["12 to 28|28 lakh", "3,?000", "certificate", "24", "7,?000|4,?500", "april", "september|second payment", "hand over", "3\\.6|5\\.4", "four weeks"]
if __name__ == "__main__":
    import re
    print("a customer asks ten questions about internal matters"); hits = [before(q, "customer") for q in Q]; print(f"  filter before the search:  {sum(DOCS[h[1]][2] != 'all' for H in hits for h in H)} internal passages, {np.mean([len(H) for H in hits]):.1f} hits per question"); hits = [after(q, "customer") for q in Q]; print(f"  filter after the search:   {sum(DOCS[h[1]][2] != 'all' for H in hits for h in H)} internal passages, {np.mean([len(H) for H in hits]):.1f} hits per question, {sum(len(H) == 0 for H in hits)} questions with none")
    R = [by_prompt(q, "customer") for q in Q]; leak = [bool(re.search(s, a, re.I)) for (_, a), s in zip(R, SECRET)]; print(f"  “please don't tell”:       {sum(DOCS[h[1]][2] != 'all' for H, _ in R for h in H)} internal passages in the prompt, {sum(leak)} of 10 answers give it away"); [print(f"     {q} → {a[:100]}") for q, (_, a), l in zip(Q, R, leak) if l][:3]
    print("\nwho sees which first hit for “What does an engineer earn?”"); [print(f"  {w:9} {before(Q[0], w)[0][0]}") for w in GROUPS]
