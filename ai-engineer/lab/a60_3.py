# Purpose: finding duplicates and nearly equal passages, also among a million: MinHash gives each text a short fingerprint, and only texts with an equal piece of it are compared. Shows what a flood of copies does to the search.
import hashlib, re, numpy as np
from collections import defaultdict
from rag import P, TEXTS, V, embed
rng = np.random.default_rng(0); keys = rng.integers(1, 2 ** 61 - 1, (64, 2), dtype=np.uint64)
def shingles(t, n=3): w = re.findall(r"\w+", t.lower()); return {" ".join(w[i:i + n]) for i in range(max(1, len(w) - n + 1))}                                 # all runs of three words
def fingerprint(t): h = np.array([int(hashlib.md5(s.encode()).hexdigest()[:15], 16) for s in shingles(t)], dtype=np.uint64); return np.array([(h * a + b).min() for a, b in keys])
base = [p[3] for p in P]; T = list(base); origin = list(range(len(P)))
for i in rng.choice(len(P), 40): T.append(base[i] + " (Printed on 1 July 2026)"); origin.append(int(i))                                                       # nearly equal: the same page printed again
for i in rng.choice(len(P), 20): T.append(base[i]); origin.append(int(i))                                                                                    # exactly equal: the file lies in two folders
print(f"{len(T)} passages. Equal checksum finds {len(T) - len(set(hashlib.sha256(t.encode()).hexdigest() for t in T))} copies")
F = np.stack([fingerprint(t) for t in T]); drawers = defaultdict(list)
for i, f in enumerate(F):
    for b in range(16): drawers[b, f[b * 4:b * 4 + 4].tobytes()].append(i)    # 16 pieces of 4: one equal piece is enough to become a candidate
pairs = {(a, b) for d in drawers.values() for i, a in enumerate(d) for b in d[i + 1:]}; same = {(a, b): (F[a] == F[b]).mean() for a, b in pairs}
dup = {b for (a, b), s in same.items() if s > .7}; print(f"MinHash compares {len(pairs)} of {len(T) * (len(T) - 1) // 2:,} pairs and finds {len(dup)} copies; really there: {len(T) - len(P)}")
i = next(k for k, p in enumerate(P) if p[0] == "returns-2026#Return window"); j = next(k for k, p in enumerate(P) if p[0] == "returns-2025#Return window"); print(f"the old and the new return window: {len(shingles(base[i]) & shingles(base[j])) / len(shingles(base[i]) | shingles(base[j])):.0%} equal runs of words, cosine {V[i] @ V[j]:.2f}")
flood = [TEXTS[k] for k in range(len(P))] + [TEXTS[i] + f" Copy {n}." for n in range(6)]; W = embed(flood); q = embed(["How long do I have to send back a mixer?"], kind="query")[0]; top = np.argsort(-(W @ q))[:5]; print("with six copies of one page, the first five hits contain", len({P[k][0] if k < len(P) else P[i][0] for k in top}), "different page(s)")
