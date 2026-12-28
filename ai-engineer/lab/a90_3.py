# Purpose: questions written by a model. The tiny model reads 40 passages of the handbook and writes a customer's question about each. How good are they, how do they differ from real ones, and what do they do to the hit rate of the search?
import re, numpy as np
from lab import ask, embed
from rag import KNOWN, P, PUBLIC, TEXTS, V, search
STOP = set("the a an of to and in is it for on with by from or as at be are was can how what when does do i my you your we me if this that there which who will not have has per".split()); W = lambda t: {w for w in re.findall(r"[a-z]{3,}", t.lower()) if w not in STOP}
idx = [i for i in range(len(P)) if PUBLIC[i] and "manual" not in P[i][1]][:40]
def write(i, real=False): return ask(f"Text from a shop's handbook:\n{P[i][3]}\n\n" + ("Write one short question a customer might ask by phone. Everyday words, don't use the words of the text, don't mention the text. The text must contain the answer.\nQuestion:" if real else "Write one question that this text answers.\nQuestion:"), max_tokens=40).strip().split("\n")[0].strip('"“”* ')
def copied(q, i): a = W(q); return len(a & W(TEXTS[i])) / max(1, len(a))
def rank(q, want): s = np.where(PUBLIC, V @ embed([q], kind="query")[0], -9.); o = list(np.argsort(-s)); return min(o.index(w) for w in want)
BAD = {**{i: "the text doesn't answer it, or it means something else" for i in (2, 7, 11, 17, 25, 29, 30, 34)}, **{i: "unclear without the text" for i in (5, 9, 13, 22)}, **{i: "muddled, or gives the answer away" for i in (3, 6, 12, 19, 28)}}      # found by reading the 40 questions by hand
def report(name, Q): h = [rank(q, w) for q, w in Q]; print(f"{name:42} {len(Q):9} | {np.mean([max(copied(q, i) for i in w) for q, w in Q]):19.0%} | {np.mean([bool(re.match(r"(what|which) (is|are|was)", q, re.I)) for q, _ in Q]):10.0%} | {np.mean([x == 0 for x in h]):9.0%} | {np.mean([x < 4 for x in h]):11.0%}")
where = {p[0]: k for k, p in enumerate(P)}; REAL = [(q, [where[d] for d in ds if d in where]) for q, _, ds, k in KNOWN if k in ("plain", "table")]
if __name__ == "__main__":
    A = [(write(i), [i]) for i in idx]; B = [(write(i, True), [i]) for i in idx]
    C = [x for k, x in enumerate(B) if k not in BAD]
    print(f"{'questions':42} {'number':>9} | words from the text | “What is …” | hit first | among first 4"); report("real ones, by people", REAL); report("model: “write a question for this text”", A); report("model: “as a customer by phone …”", B); report("  of these, after reading them", C)
    from collections import Counter; print(f"\nthrown out by reading: {len(BAD)} of 40"); [print(f"  {n}  {w:58} e.g. “{B[next(i for i in BAD if BAD[i] == w)][0]}”") for w, n in Counter(BAD.values()).most_common()]
    print("\nfor the same passage (cash refunds):"); k = next(j for j, i in enumerate(idx) if P[i][0] == "refunds#Cash on delivery"); print("  person: I paid cash. How do I get my refund?\n  model:  " + A[k][0] + "\n  as a customer: " + B[k][0])
