# Purpose: step 2: BM25 from the lists. Rare words count more, a word repeated ten times isn't worth ten times as much, and long texts are pulled down. Checked against the formula worked out text by text.
import math, time, numpy as np
from collections import Counter
from b10_1 import Index, docstrings, words
def bm25(ix, query, k1=1.5, b=.75):
    s = np.zeros(ix.N, np.float32)
    for w in words(query, ix.stem):
        if w not in ix.post: continue
        d, f = ix.post[w]; idf = math.log(1 + (ix.N - len(d) + .5) / (len(d) + .5)); s[d] += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * ix.len[d] / ix.avg))          # only the texts in the list are touched
    return s
def by_hand(texts, query, k1=1.5, b=.75):          # the same formula, text by text, as it's written in the books
    C = [Counter(words(t)) for t in texts]; N = len(C); L = [sum(c.values()) for c in C]; A = sum(L) / N; out = []
    for c, l in zip(C, L): out.append(sum(math.log(1 + (N - sum(w in x for x in C) + .5) / (sum(w in x for x in C) + .5)) * c[w] * (k1 + 1) / (c[w] + k1 * (1 - b + b * l / A)) for w in words(query) if c[w]))
    return np.array(out)
if __name__ == "__main__":
    D = docstrings(3000); ix = Index(D); q = "Return the number of bytes written to the file"; a, h = bm25(ix, q), by_hand(D, q); print(f"3,000 texts: largest difference to the formula by hand {np.abs(a - h).max():.0e}; best text: {D[a.argmax()][:70]!r}")
    print("\nhow much is a word worth? idf for:", ", ".join(f"{w} {math.log(1 + (ix.N - len(ix.post[w][0]) + .5) / (len(ix.post[w][0]) + .5)):.2f}" for w in ("the", "file", "bytes", "written") if w in ix.post))
    one = lambda f, l, k1=1.5, b=.75, A=40: f * (k1 + 1) / (f + k1 * (1 - b + b * l / A)); print("\nthe same word 1, 2, 5, 20 times in a text of normal length:", " ".join(f"{one(f, 40):.2f}" for f in (1, 2, 5, 20)), f"(never more than k1 + 1 = 2.5)\nonce, in a text of 10, 40, 160 words: {one(1, 10):.2f} {one(1, 40):.2f} {one(1, 160):.2f}")
    big = Index(docstrings(100_000)); t = time.perf_counter(); [bm25(big, x) for x in ("parse a url", "timezone offset", "raise ValueError if the socket is closed")]; print(f"\n100,000 texts: {(time.perf_counter() - t) / 3 * 1000:.0f} ms per question")
