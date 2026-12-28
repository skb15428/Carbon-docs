# Purpose: pages, like in an operating system. Every conversation has a table: my page 0 lies in place 7, my page 1 in place 2 … The places needn't be next to each other. Then the proof: attention calculated over scattered pages gives exactly the same as over one connected piece.
import numpy as np
class Pages:
    def __init__(s, places, size, d): s.size, s.K, s.V, s.free, s.table, s.n = size, np.zeros((places, size, d)), np.zeros((places, size, d)), list(range(places))[::-1], {}, {}
    def add(s, who, k, v):          # one more token: a new page only when the last one is full
        t = s.table.setdefault(who, []); n = s.n.get(who, 0)
        if n % s.size == 0:
            if not s.free: return False
            t.append(s.free.pop())
        s.K[t[-1], n % s.size], s.V[t[-1], n % s.size] = k, v; s.n[who] = n + 1; return True
    def notes(s, who): t, n = s.table[who], s.n[who]; return s.K[t].reshape(-1, s.K.shape[-1])[:n], s.V[t].reshape(-1, s.V.shape[-1])[:n]
    def leave(s, who): s.free += s.table.pop(who); del s.n[who]
def attention(q, K, V): w = np.exp(K @ q / len(q) ** .5); return w @ V / w.sum()
if __name__ == "__main__":
    r = np.random.default_rng(0); P = Pages(12, 4, 16); real = {w: [] for w in "ABC"}
    for i in range(14):          # A, B and C are written at the same time, C leaves in between, D takes the free places
        for w in "ABC" if i < 9 else "ABD": real.setdefault(w, []); k, v = r.normal(size=16), r.normal(size=16); P.add(w, k, v) and real[w].append((k, v))
        if i == 8: print("after 9 tokens each:", P.table, "free:", P.free); P.leave("C"); print("C has finished, its places are free at once:", P.free)
    print("after 14 rounds:    ", P.table, "free:", P.free); q = r.normal(size=16)
    for w in "ABD": K, V = P.notes(w); a, b = attention(q, K, V), attention(q, np.array([k for k, _ in real[w]]), np.array([v for _, v in real[w]])); assert np.array_equal(a, b)
    print("attention over scattered pages = over one connected piece, to the last digit\n"); n = {w: P.n[w] for w in P.table}; print("tokens:", n, "| places in use:", sum(len(t) for t in P.table.values()), "of 12 | wasted at most 3 tokens per conversation:", {w: len(P.table[w]) * 4 - P.n[w] for w in P.table})
