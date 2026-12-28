# Purpose: search as a tool the model calls itself. A loop in 25 lines: the model writes SEARCH: … or ANSWER: …, the program carries it out and gives back the result, at most four rounds. Compared with one fixed search.
import re
from lab import chat
from rag import KNOWN, NONE, answer, refused, right, search
RULES = "You answer questions about the shop Kaveri Home. You know nothing about it yourself, but you can look things up in its handbook. Every message of yours is one line. To look something up: SEARCH: a few words. To answer: ANSWER: one short sentence with exact numbers. If the handbook has nothing about it: ANSWER: I don't know."
def agent(q, rounds=4, must_search=False):
    m = [{"role": "system", "content": RULES}, {"role": "user", "content": q}]; seen, searches = set(), []
    for r in range(rounds):
        t = f"SEARCH: {q}" if must_search and r == 0 else chat(m, max_tokens=60).strip().split("\n")[0]; m.append({"role": "assistant", "content": t})                      # must_search: the program does the first search itself
        if not t.upper().startswith("SEARCH"): return re.sub(r"^ANSWER:\s*", "", t, flags=re.I), searches
        w = t.split(":", 1)[-1].strip(); searches.append(w); hits = [h for h in search(w, 5) if h[0] not in seen][:3]; seen |= {h[0] for h in hits}
        m.append({"role": "user", "content": "Found in the handbook:\n\n" + ("\n\n".join(f"{h[2]}: {h[3]}" for h in hits) or "nothing new") + f"\n\nThe question was: {q}\n" + ("Give your ANSWER now." if r >= rounds - 2 or searches.count(w) > 1 else "Give your ANSWER, or SEARCH with other words.")})
    return "I don't know", searches
if __name__ == "__main__":
    fixed = [answer(x[0], search(x[0])) for x in KNOWN + NONE]; L = len(KNOWN); print(f"{'':36} right of {L} | refused of {len(NONE)} | model calls | never searched | searched twice or more")
    print(f"{'one fixed search':36} {sum(right(a, x[1]) for a, x in zip(fixed, KNOWN)):8} | {sum(map(refused, fixed[L:])):12} | {1:11} |"); keep = {}
    for name, must in (("the model decides everything", False), ("first search fixed, then it decides", True)): R = keep[name] = [agent(x[0], must_search=must) for x in KNOWN + NONE]; n = [len(s) for _, s in R]; print(f"{name:36} {sum(right(a, x[1]) for (a, _), x in zip(R, KNOWN)):8} | {sum(refused(a) for a, _ in R[L:]):12} | {(sum(n) + (0 if must else len(R))) / len(R):11.1f} | {sum(k == 0 for k in n):14} | {sum(k > 1 for k in n):5}")
    for k in (0, 1, 13): print(f"\n{KNOWN[k][0]}"); [print(f"  {name}: searched {R[k][1]} → {R[k][0][:90]}") for name, R in keep.items()]
