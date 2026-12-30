# Purpose: solution to the exercise: a complete tokenizer: learn, save, load, special pieces, limits on what's allowed, compared with a real one (tiktoken-style ranks) on odd texts.
import json, random
from b3_1 import book
from b3_2 import decode, encode_word
from b3_4 import WORDS, train_fast
import re
class Tokenizer:
    def __init__(s, merges, special=()): s.merges = merges; s.piece = {i: bytes([i]) for i in range(256)}; [s.piece.__setitem__(n, s.piece[a] + s.piece[b]) for (a, b), n in sorted(merges.items(), key=lambda x: x[1])]; s.special = {t: max(s.piece) + 1 + i for i, t in enumerate(special)}; s.piece |= {i: t.encode() for t, i in s.special.items()}; s.cache = {}
    @classmethod
    def learn(cls, text, size, special=()): return cls(train_fast(text, size - 256 - len(special))[0], special)
    def save(s, f): json.dump({"merges": [list(p) for p, _ in sorted(s.merges.items(), key=lambda x: x[1])], "special": list(s.special)}, open(f, "w"))          # the order IS the information; the numbers follow from it
    @classmethod
    def load(cls, f): d = json.load(open(f)); return cls({tuple(p): 256 + i for i, p in enumerate(d["merges"])}, d["special"])
    def encode(s, text, special=False):
        if special and s.special: return [i for part in re.split("(" + "|".join(map(re.escape, s.special)) + ")", text) for i in ([s.special[part]] if part in s.special else s.encode(part))]
        out = []
        for w in WORDS.findall(text):
            if w not in s.cache:
                if len(s.cache) > 100_000: s.cache.clear()
                s.cache[w] = encode_word(list(w.encode()), s.merges)
            out += s.cache[w]
        return out
    def decode(s, ids): return decode(ids, s.piece)
    def __len__(s): return len(s.piece)
if __name__ == "__main__":
    t = Tokenizer.learn(book(600_000), 2000, ["<|end|>", "<|user|>"]); t.save("/tmp/tok.json"); u = Tokenizer.load("/tmp/tok.json"); assert len(t) == 2000 == len(u)
    r = random.Random(0); letters = "abc xyz  \n\t0123456789.,;(){}äößéनमस्ते₹€🙂👨‍👩‍👧中文\u200b\x00_"
    for k in range(3000): s = "".join(r.choice(letters) for _ in range(r.randint(0, 40))); a = t.encode(s); assert t.decode(a) == s and u.encode(s) == a
    assert t.encode("hi<|end|>", True)[-1] == t.special["<|end|>"] and t.special["<|end|>"] not in t.encode("hi<|end|>"); print("3,000 odd texts: there and back the same, before and after saving"); d = lambda x: len(x) / len(t.encode(x))
    print("letters per piece: code {:.1f}, English {:.1f}, Hindi {:.1f}, numbers {:.1f}".format(d(book()[700_000:720_000]), d("The parcel arrived yesterday and the lamp works very well, thank you."), d("पार्सल कल आया और दीपक बहुत अच्छा काम करता है"), d("1240 88213 4410 99812"))); print("everything right")
