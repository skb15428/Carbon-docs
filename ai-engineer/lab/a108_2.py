# Purpose: where do you look up quickly which beginning is already there? A radix tree: common beginnings are stored once as a trunk, differences are branches. A whole day of conversations is played: how much comes from the cache if only the last one is kept, if pages are looked up by fingerprint, and with the tree?
import numpy as np
class Radix:          # node: [tokens on this edge, children by first token, last used]; room in tokens, the leaf that hasn't been used for longest goes first
    def __init__(s, room): s.root, s.room, s.size, s.t = [(), {}, 0], room, 0, 0
    def look(s, ids):          # how many tokens at the front are known? On the way everything touched gets a fresh time stamp
        s.t += 1; node, i = s.root, 0; node[2] = s.t
        while i < len(ids) and (c := node[1].get(ids[i])):
            e = c[0]; k = 0
            while k < len(e) and i + k < len(ids) and e[k] == ids[i + k]: k += 1
            if k < len(e): rest = [e[k:], c[1], c[2]]; c[0], c[1] = e[:k], {e[k]: rest}          # they part in the middle of an edge: split it here
            c[2] = s.t; i += k; node = c
            if k < len(e): break
        return i, node
    def add(s, ids):
        i, node = s.look(ids)
        if i < len(ids): node[1][ids[i]] = [tuple(ids[i:]), {}, s.t]; s.size += len(ids) - i
        while s.size > s.room: s.evict()
        return i
    def evict(s):
        best = None; stack = [(s.root, None, None)]
        while stack:
            n, up, key = stack.pop()
            if not n[1] and up is not None and (best is None or n[2] < best[0][2]): best = (n, up, key)
            stack += [(c, n, k) for k, c in n[1].items()]
        n, up, key = best; s.size -= len(n[0]); del up[1][key]
class Blocks:          # as in vLLM: pages of 16 tokens, name of a page = fingerprint of everything up to there
    def __init__(s, room, size=16): s.d, s.room, s.b = {}, room // size, size
    def add(s, ids):
        h, n = 0, 0; hit = True
        for i in range(0, len(ids) - s.b + 1, s.b):
            h = hash((h, tuple(ids[i:i + s.b])))
            if hit and h in s.d: n += s.b
            else: hit = False
            s.d.pop(h, None); s.d[h] = 1
            if len(s.d) > s.room: s.d.pop(next(iter(s.d)))
        return n
def day(n=300, seed=0, doc=0):          # conversations with 1 to 8 rounds (doc: each brings a document of so many tokens), three assistants with their own system prompts; each round sends everything so far again
    r = np.random.default_rng(seed); T = lambda k: r.integers(0, 50000, k).tolist(); S = [T(1500), T(900), T(2200)]; ev = []
    for c in range(n):
        ids, t = list(S[r.choice(3, p=[.5, .3, .2])]) + T(doc), r.uniform(0, 3600)
        for _ in range(int(r.integers(1, 9))): ids = ids + T(int(r.lognormal(4.2, .6))); ev.append((t, tuple(ids))); ids = ids + T(int(r.lognormal(5.2, .5))); t += r.exponential(60) + 10
    return [x for _, x in sorted(ev)]
if __name__ == "__main__":
    D = day(); N = sum(map(len, D)); print(f"{len(D)} requests, on average {N / len(D):,.0f} tokens\nroom for notes | only the one before | pages with fingerprints | radix tree")
    last, a = (), 0
    for x in D: a += next((i for i, (p, q) in enumerate(zip(last, x)) if p != q), min(len(last), len(x))); last = x
    for room in (20_000, 60_000, 200_000): B, R = Blocks(room), Radix(room); b, c = sum(B.add(x) for x in D), sum(R.add(x) for x in D); print(f"{room:7,} tokens | {a / N:19.0%} | {b / N:23.0%} | {c / N:.0%}")
