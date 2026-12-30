# Purpose: step 5: make it fast. Three ideas: count each different word only once, only correct the counts that change, and find the most frequent pair with a heap. Same result as the slow one.
import heapq, time
from collections import Counter, defaultdict
from b3_1 import WORDS, book, merge, pairs, train_slow
from b3_2 import encode, encode_word
def train_unique(text, n):          # idea 1: 'the' occurs 10,000 times but is merged once
    W = Counter(WORDS.findall(text)); words = [[list(w.encode()), k] for w, k in W.items()]; merges, piece = {}, {i: bytes([i]) for i in range(256)}
    for new in range(256, 256 + n):
        c = Counter()
        for w, k in words:
            for p in zip(w, w[1:]): c[p] += k
        best = max(c, key=lambda p: (c[p], piece[p[0]], piece[p[1]])); merges[best] = new; piece[new] = piece[best[0]] + piece[best[1]]
        for w in words: w[0] = merge(w[0], best, new)
    return merges, piece
class Order:          # for the heap: largest count first, draws like in the slow version
    __slots__ = ("n", "p", "k")
    def __init__(s, n, p, piece): s.n, s.p, s.k = n, p, (piece[p[0]], piece[p[1]])
    def __lt__(s, o): return s.n > o.n if s.n != o.n else s.k > o.k
def train_fast(text, n):          # ideas 2 and 3: only touch the words in which the pair occurs
    W = Counter(WORDS.findall(text)); words = [list(w.encode()) for w in W]; K = list(W.values()); merges, piece = {}, {i: bytes([i]) for i in range(256)}; c, where = Counter(), defaultdict(set)
    for i, w in enumerate(words):
        for p in zip(w, w[1:]): c[p] += K[i]; where[p].add(i)
    heap = [Order(k, p, piece) for p, k in c.items()]; heapq.heapify(heap)
    for new in range(256, 256 + n):
        while heap and c[heap[0].p] != heap[0].n: heapq.heappop(heap)          # out of date: the count's changed since
        if not heap: break
        best = heap[0].p; merges[best] = new; piece[new] = piece[best[0]] + piece[best[1]]; touched = set()
        for i in list(where.pop(best)):
            w = words[i]
            for p in zip(w, w[1:]): c[p] -= K[i]; touched.add(p)
            w = words[i] = merge(w, best, new)
            for p in zip(w, w[1:]): c[p] += K[i]; where[p].add(i); touched.add(p)
        for p in touched:
            if c[p] > 0: heapq.heappush(heap, Order(c[p], p, piece))
    return merges, piece
def encode_cached(text, merges, cache):
    out = []
    for w in WORDS.findall(text):
        if w not in cache: cache[w] = encode_word(list(w.encode()), merges)
        out += cache[w]
    return out
if __name__ == "__main__":
    f = lambda g, *a: (time.perf_counter(), g(*a), time.perf_counter()); T = book(200_000); base = None
    for name, g in (("slow", train_slow), ("different words once", train_unique), ("and only what changes", train_fast)): a, r, b = f(g, T, 300); base = base or (b - a, r[0]); print(f"{name:24} 300 merges {b - a:7.2f} s  {base[0] / (b - a):6.0f} × as fast   same merges: {r[0] == base[1]}")
    B = book(); a, (M, P), b = f(train_fast, B, 8000); print(f"\n{len(B) / 1e6:.1f} million letters, 8,000 merges: {b - a:.0f} s. Late ones:", " ".join(repr(P[i].decode("utf8", "replace")) for i in range(8200, 8206)))
    t = B[-1_000_000:]; a, x, b = f(encode, t, M); c, y, d = f(encode_cached, t, M, {}); assert x == y; print(f"encoding 1 million letters: {b - a:.1f} s, with a memory for words {d - c:.2f} s = {1 / (d - c):.1f} million letters a second; {len(t) / len(x):.2f} letters per piece")
    print("letters per piece with more merges:", "  ".join(f"{n}: {len(t) / len(encode_cached(t, {p: i for p, i in M.items() if i < 256 + n}, {})):.2f}" for n in (0, 250, 1000, 4000, 8000)))
