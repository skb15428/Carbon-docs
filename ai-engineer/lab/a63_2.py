# Purpose: late interaction (the idea of ColBERT): keep one vector per word instead of one per passage, and let each word of the question look for its best partner. Better hits, but how much memory?
import numpy as np
from lab import _run
from a62_2 import place
from rag import KNOWN, P, PUBLIC, TEXTS, V, embed
def word_vectors(texts, model="minilm"): return [(h[i][m[i] > 0] / np.linalg.norm(h[i][m[i] > 0], axis=1, keepdims=True))[1:-1] for h, m in _run(model, texts, 16) for i in range(len(h))]
D = word_vectors(TEXTS); Q = word_vectors([x[0] for x in KNOWN]); gold = [[i for i, p in enumerate(P) if p[0] in x[2]] for x in KNOWN]
maxsim = lambda q, d: (q @ d.T).max(1).sum()                                  # each word of the question: its best partner; then add up
hide = lambda s: np.where(PUBLIC, s, -99.); M = embed(TEXTS, "minilm"); one = [hide(M @ embed([x[0]], "minilm", "query")[0]) for x in KNOWN]; many = [hide(np.array([maxsim(q, d) for d in D])) for q in Q]
def show(n, L, size): r = [place(s, g) for s, g in zip(L, gold)]; print(f"{n:38} first {sum(x == 1 for x in r):2} | among 4 {sum(x <= 4 for x in r):2} | 1/rank {np.mean([1 / x for x in r]):.2f} | {size:6.1f} KB per passage")
n = np.mean([len(d) for d in D]); show("MiniLM, one vector per passage", one, 384 * 4 / 1024); show(f"MiniLM, one per word (about {n:.0f} words)", many, n * 384 * 4 / 1024)
B = [np.packbits(d > 0, axis=1) for d in D]; back = [np.unpackbits(b, axis=1)[:, :384] * 2. - 1 for b in B]; show("  the same with 1 bit per number", [hide(np.array([maxsim(q, b) for b in back])) for q in Q], n * 48 / 1024)
from lab import _onnx
q = "What does shipping to Ladakh cost?"; i = [x[0] for x in KNOWN].index(q); j = gold[i][0]; tok = _onnx("minilm")[1]; ids = lambda t: (lambda e: [tok.id_to_token(a) for a, m in zip(e.ids, e.attention_mask) if m][1:-1])(tok.encode(t)); a, b = ids(q), ids(TEXTS[j]); s = Q[i] @ D[j].T
print("\nwho finds whom:  ", "  ".join(f"{w}→{b[k]}" for w, k in zip(a, s[:, :len(b)].argmax(1))))
