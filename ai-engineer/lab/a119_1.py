# Purpose: how often does a question come word for word a second time? 5,000 questions as people type them, and what a little tidying up before the comparison brings. Plus: how long an answer from the memory takes.
import hashlib, json, re, time, unicodedata
import numpy as np
from twins import SAME, T
def typed(q, r):          # as people type: with and without capitals, question marks, spaces, greetings
    q = q.lower() if r.random() < .45 else q; q = q.rstrip("?.") if r.random() < .4 else q + "?" if r.random() < .05 else q; q = q.replace(" ", "  ", 1) if r.random() < .06 else q; q = r.choice(["Hi, ", "Hello! ", "Hey "]) + q if r.random() < .15 else q; return (q + " thanks" if r.random() < .06 else q) + (" " if r.random() < .1 else "")
def tidy(q): q = unicodedata.normalize("NFKC", q).lower().strip(); q = re.sub(r"^(hi|hello|hey)[,! ]+", "", q); q = re.sub(r"\s*(thanks|thank you|please)[.! ]*$", "", q); return re.sub(r"\s+", " ", re.sub(r"[?!.,]+(?=\s|$)", "", q)).strip()
key = lambda **k: hashlib.sha256(json.dumps(k, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
def stream(n=5000, seed=0):          # popular questions often, rare ones seldom, and a third asks something that nobody else asks
    r = np.random.default_rng(seed); A = [x for i, (q, s, _) in enumerate(T) for x in (q, *s)]; p = 1 / np.arange(1, len(A) + 1) ** .8; o = r.permutation(len(A)); return [typed(A[o[r.choice(len(A), p=p / p.sum())]], r) if r.random() < .65 else f"my very own question number {i}" for i in range(n)]
if __name__ == "__main__":
    X = stream(); print("5,000 questions, compared with all the earlier ones\nhow it's compared              | already known")
    for n, f in (("letter by letter", str), ("tidied up beforehand", tidy)): seen, h = set(), 0; [(h := h + (f(x) in seen), seen.add(f(x))) for x in X]; print(f"{n:30} | {h / len(X):.0%}")
    print("\nfor example:", repr("Hi, what does  delivery to Pune cost thanks "), "→", repr(tidy("Hi, what does  delivery to Pune cost thanks ")))
    from lab import ask; D = {}; q = "What does delivery to Pune cost?"; t = time.perf_counter(); import lab; a = lab.llm().create_chat_completion([{"role": "user", "content": "Delivery to Pune is free from 499 rupees, else 49. " + q + " /no_think"}], max_tokens=60, temperature=0)["choices"][0]["message"]["content"]; b = time.perf_counter(); D[key(q=tidy(q), model="small", prompt="v3")] = a; c = time.perf_counter(); D[key(prompt="v3", model="small", q=tidy("what does delivery to pune cost"))]; d = time.perf_counter(); print(f"\nanswer of the small model: {(b - t) * 1000:,.0f} ms, from the memory: {(d - c) * 1000:.2f} ms")
