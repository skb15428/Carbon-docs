# Purpose: step 1: learn the pieces. Text becomes bytes, then the most frequent neighbouring pair is merged into a new piece, again and again. The slow version that everyone writes first, 20 lines.
import re, sys, time
from collections import Counter
WORDS = re.compile(r" ?[^\W\d_]+| ?\d{1,3}| ?(?:[^\s\w]|_)+|\s+(?!\S)|\s+")          # split into words first (the space belongs to the word behind it): nothing's merged across a word's border
def pairs(ids): return Counter(zip(ids, ids[1:]))
def merge(ids, pair, new):
    out, i = [], 0
    while i < len(ids):
        if i + 1 < len(ids) and (ids[i], ids[i + 1]) == pair: out.append(new); i += 2
        else: out.append(ids[i]); i += 1
    return out
def train_slow(text, n):          # counts everything again in every round
    words = [list(w.encode()) for w in WORDS.findall(text)]; merges, piece = {}, {i: bytes([i]) for i in range(256)}
    for new in range(256, 256 + n):
        c = Counter()
        for w in words: c.update(pairs(w))
        if not c: break
        best = max(c, key=lambda p: (c[p], piece[p[0]], piece[p[1]]))          # a tie needs a fixed rule, otherwise two machines learn two tokenizers
        merges[best] = new; piece[new] = piece[best[0]] + piece[best[1]]; words = [merge(w, best, new) for w in words]
    return merges, piece
def book(n=None):          # a text to learn from: the program files that come with Python, 5 million letters
    import glob, os; t = "".join(open(f, encoding="utf8", errors="ignore").read() for f in sorted(glob.glob(os.path.dirname(os.__file__) + "/pydoc_data/*.py") + glob.glob(os.path.dirname(os.__file__) + "/*.py"))); return t[:n] if n else t
if __name__ == "__main__":
    t = "low lower lowest new newer newest"; ids = list(t.encode()); print("bytes:", ids[:12], "…", len(ids)); w = [list(x.encode()) for x in WORDS.findall(t)]; m, p = train_slow(t, 8)
    print("merged one after the other:", ", ".join(repr(p[i].decode()) for i in range(256, 264)))
    T = book(200_000); s = time.perf_counter(); m, p = train_slow(T, 100); s = time.perf_counter() - s; print(f"\n200,000 letters, 100 merges: {s:.1f} s. First ones:", " ".join(repr(p[i].decode()) for i in range(256, 272)), f"\n30,000 merges on 1 GB of text like that: about {s / 100 * 30_000 * 5000 / 86400:,.0f} days")
