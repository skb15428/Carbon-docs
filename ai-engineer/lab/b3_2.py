# Purpose: step 2 and 3: new text → numbers and back. The merges have to be applied in the order in which they were learned; and single numbers mustn't be turned into letters one by one.
import re
from b3_1 import WORDS, book, merge, pairs, train_slow
def encode_word(ids, merges):
    while len(ids) > 1:
        p = min(pairs(ids), key=lambda p: merges.get(p, 1e9))          # the one learned EARLIEST, not the one that stands furthest left
        if p not in merges: break
        ids = merge(ids, p, merges[p])
    return ids
def encode(text, merges): return [i for w in WORDS.findall(text) for i in encode_word(list(w.encode()), merges)]
def decode(ids, piece): return b"".join(piece[i] for i in ids).decode("utf8", errors="replace")          # first put all the bytes together, then make letters
def left_to_right(ids, merges):          # wrong: takes the first pair that's allowed
    i = 0
    while i + 1 < len(ids):
        if (ids[i], ids[i + 1]) in merges: ids = ids[:i] + [merges[ids[i], ids[i + 1]]] + ids[i + 2:]; i = max(i - 1, 0)
        else: i += 1
    return ids
if __name__ == "__main__":
    T = book(300_000); M, P = train_slow(T, 500); show = lambda ids: " | ".join(P[i].decode("utf8", "replace") for i in ids); print("the function returns the largest value →", show(encode("the function returns the largest value", M)))
    ws = [w for w in dict.fromkeys(WORDS.findall(book()[400_000:700_000])) if len(w) > 3 and w.strip().isalpha()]; bad = [w for w in ws if left_to_right(list(w.encode()), M) != encode_word(list(w.encode()), M)]; w = bad[0]; print(f"\nmerged from left to right instead of in the order learned: {len(bad) / len(ws):.0%} of {len(ws):,} words come out differently, e.g. {w!r}: {show(left_to_right(list(w.encode()), M))} instead of {show(encode_word(list(w.encode()), M))}")
    for t in ("नमस्ते", "₹1,240 🙂", "", "  \n\n a"): ids = encode(t, M); assert decode(ids, P) == t; print(f"{t!r:16} → {len(ids):2} numbers → back again: the same")
    ids = encode("₹🙂", M); print("\neach number turned into letters by itself:", "".join(P[i].decode("utf8", "replace") for i in ids), "| all bytes first:", decode(ids, P)); print("for a stream: hold back until the letter's complete:"); buf = b""
    for i in ids:
        buf += P[i]
        try: print(f"   {P[i]!r:8} → {buf.decode()}"); buf = b""
        except UnicodeDecodeError: print(f"   {P[i]!r:8} → wait")
    old = re.compile(r" ?[^\W\d_]+| ?\d{1,3}| ?[^\s\w]+|\s+(?!\S)|\s+"); t = "def my_name(self): return self._x"; print(f"\nmy first rule for splitting made {t!r} into {''.join(old.findall(t))!r}: the _ fits none of the parts and disappears without an error message")
