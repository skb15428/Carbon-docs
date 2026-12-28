# Purpose: what does prompt caching save, measured in seconds? The handbook in front of every question: how long until the first word when the model has to read everything, and when only the question at the end is new? And what a date at the very beginning does to it.
import time
from lab import llm
from a71_1 import BOOK
from rag import KNOWN, SYSTEM
m = llm(); n = lambda t: len(m.tokenize(t.encode(), add_bos=False)); QS = [q for q, *_ in KNOWN[:6]]
def first_word(system, user): t = time.time(); m.create_chat_completion([{"role": "system", "content": system}, {"role": "user", "content": user}], max_tokens=1, temperature=0); return time.time() - t
print(f"handbook {n(BOOK):,} tokens, a question about {n(QS[0])}\n\nseconds until the first word, question 1 to 6:")
def series(name, system, user):
    m.reset(); m.create_chat_completion([{"role": "user", "content": "Hello."}], max_tokens=1); s = [first_word(system(i), user(q)) for i, q in enumerate(QS)]; print(f"  {name:34} " + " ".join(f"{x:5.1f}" for x in s) + f"   sum {sum(s):5.1f}")
series("handbook first, question last", lambda i: SYSTEM + "\n\n" + BOOK, lambda q: q)
series("the time of day at the very start", lambda i: f"It is 10:{41 + i}. " + SYSTEM + "\n\n" + BOOK, lambda q: q)
series("question first, handbook after it", lambda i: SYSTEM, lambda q: f"Question: {q}\n\nHandbook:\n{BOOK}")
from rag import search, sources
series("only the 4 best passages", lambda i: SYSTEM, lambda q: f"{sources(search(q))}\n\nQuestion: {q}")
