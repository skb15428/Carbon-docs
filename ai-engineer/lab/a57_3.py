# Purpose: 32 bits → 8 bits → 1 bit per number, on real text vectors. How much is lost, and how much comes back if you fetch a few more and compare them exactly?
import re, numpy as np
from pydoc_data.topics import topics
from lab import embed
T = sorted({s.strip() for t in topics.values() for s in re.split(r"(?<=[.:])\s+|\n\n", re.sub(r"[ \t]+", " ", t)) if 60 < len(s) < 400}); V = embed(T, "bge"); print(f"{len(T):,} sentences from Python's handbook × {V.shape[1]} numbers"); rng = np.random.default_rng(0)
qi = rng.choice(len(T), 300, replace=False); Q = V[qi]; keep = lambda S, k: np.argsort(-S, axis=1)[:, 1:k + 1]                              # 1: without the sentence itself
true = keep(Q @ V.T, 10); rec = lambda got: np.mean([len(set(a) & set(b)) / 10 for a, b in zip(got, true)])
def rescored(S, k): c = keep(S, k); return np.stack([i[np.argsort(-(V[i] @ q))[:10]] for i, q in zip(c, Q)])
lo, hi = np.quantile(V, .001, 0), np.quantile(V, .999, 0); I8 = np.clip(np.round((V - lo) / (hi - lo) * 255), 0, 255); back = I8 / 255 * (hi - lo) + lo
m = V.mean(0); bits = V > m; ham = lambda q: (bits == (q > m)).sum(1); B1 = np.stack([ham(q) for q in Q]).astype(float); mix = (Q - m) @ np.where(bits, 1., -1.).T                               # question with full precision, passages 1 bit
print("                         bytes | recall@10 | fetch 50, compare exactly | fetch 200")
for name, by, S in (("float32", 384 * 4, Q @ V.T), ("int8", 384, Q @ back.T), ("1 bit, count equal bits", 48, B1), ("1 bit, question exact", 48, mix)): print(f"{name:24}{by:6} | {rec(keep(S, 10)):8.1%}  | {rec(rescored(S, 50)):18.1%}        | {rec(rescored(S, 200)):7.1%}")
