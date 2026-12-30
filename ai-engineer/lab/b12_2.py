# Purpose: step 2: the prompt with numbered sources. What the model gets to see, how long it is, and what the sources change: the same small model, once without and once with them, on the 21 questions of the exam that can be answered.
import numpy as np
from b12_1 import Library, load
from lab import ask, llm
from shop import Q, right, refused
SYSTEM = "You are the assistant of the shop Kaveri Home. Answer only from the sources. If the sources are about something else, say: I don't know."
def sources(parts): return "\n\n".join(f"[{i + 1}] {p[1]['title']}: {p[2]}\n{p[3]}" for i, p in enumerate(parts))
def prompt(q, parts): return f"Question: {q}\n\nSources:\n{sources(parts)}\n\nQuestion: {q}\nAnswer in one short sentence with the exact numbers from the sources."          # the question twice: before and after the sources
def exam():          # 30 questions: 21 with an answer (12 ordinary, 4 codes, 4 tables, 1 from two texts), 5 that have no answer, 4 that only staff may know
    K = [x for x in Q if x[2] and x[3] != "staff"]; pick = lambda k, n: [x for x in K if x[3] == k][:n]; return pick("plain", 12) + pick("code", 4) + pick("table", 4) + pick("two sources", 1), [x for x in Q if not x[2]] + [x for x in Q if x[3] == "staff"]
if __name__ == "__main__":
    L = Library(load()); good, bad = exam(); q = good[0]; p = prompt(q[0], L.search(q[0])); print(SYSTEM + "\n\n" + p[:620] + " …\n"); n = len(llm().tokenize((SYSTEM + p).encode())); print(f"pieces in this prompt: {n:,}; at ₹80 per million: ₹{n * 80 / 1e6:.3f} a question\n")
    a = [right(ask(f"{x[0]}\nAnswer in one short sentence.", "You are the assistant of the shop Kaveri Home."), x[1]) for x in good]; b = [right(ask(prompt(x[0], L.search(x[0])), SYSTEM, max_tokens=80), x[1]) for x in good]
    print(f"21 questions with an answer: without sources {np.mean(a):.0%} right, with the 4 sources {np.mean(b):.0%} right")
    for x in good[:3]: print(f"   {x[0]} → {ask(prompt(x[0], L.search(x[0])), SYSTEM, max_tokens=80)}")
