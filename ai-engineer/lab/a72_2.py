# Purpose: where is it worth working? First the ceilings: what if the search were perfect, or the model? Then real repairs one after the other, each measured with the same 55 questions, so that you see which one brings something.
from lab import ask, rerank
from rag_first import P, Q, answer, right, search
from shop import DOCS
known = [x for x in Q if x[2]]; gold = lambda x: [p for p in P if p[0] in x[2]]; text = lambda p: f"{DOCS[p[1]][0]}: {p[2]}\n{p[3]}"
def better(q, k): hits = search(q, 20); s = rerank(q, [text(p) for p in hits]); return [hits[i] for i in (-s).argsort()[:k]]
def prompt2(q, hits): return ask(f"Question: {q}\n\nSources:\n" + "\n\n".join(f"[{i + 1}] {text(p)}" for i, p in enumerate(hits)) + f"\n\nQuestion: {q}\nAnswer in one short sentence with the exact numbers from the sources.", "You are the assistant of the shop Kaveri Home. Answer only from the sources. If the sources are about something else, say: I don't know.", max_tokens=80)
def run(name, f): print(f"  {name:46} {sum(right(f(x), x[1]) for x in known):2} of 55")
base = lambda x: answer(x[0], search(x[0]))
if __name__ == "__main__":
    print("ceilings:"); run("today", base); run("with a perfect search (right passage only)", lambda x: answer(x[0], gold(x))); print(f"  {'with a perfect model (right passage found)':46} {sum(any(h[0] in x[2] for h in search(x[0])) for x in known):2} of 55")
    print("\nrepairs, each one alone:"); run("today", base); run("search better: reranker", lambda x: answer(x[0], better(x[0], 4))); run("fewer passages: 2 instead of 4", lambda x: answer(x[0], search(x[0], 2))); run("better prompt: question twice, “exact numbers”", lambda x: prompt2(x[0], search(x[0])))
    print("\none after the other:"); run("prompt + 2 passages", lambda x: prompt2(x[0], search(x[0], 2))); run("prompt + 2 passages + reranker", lambda x: prompt2(x[0], better(x[0], 2)))
