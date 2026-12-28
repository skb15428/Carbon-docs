# Purpose: a small piece has forgotten where it comes from. Five ways of giving it its context back: title, heading, a sentence written by a model, late chunking, and small-to-big (search small, hand over the whole section).
import re, numpy as np
from a61_1 import DOCS, KNOWN, docs, key, recursive
from lab import _onnx, ask, embed
from rag import right
SIZE = 25; C = []                                                             # (document, heading, section, piece of about 25 words)
for n, (title, text) in docs.items():
    for sec in ("\n" + text).split("\n## "):
        if sec.strip(): h, b = sec.strip().split("\n", 1); C += [(n, h, b, c.strip()) for c in recursive(b, SIZE, ("\n", ". ", " ")) if c.strip()]
def context(n, piece): return ask(f"<document>\n{docs[n][0]}\n{docs[n][1]}\n</document>\n<piece>\n{piece}\n</piece>\nIn one short sentence: which document and which subject or product is this piece from?", max_tokens=50)
def late():                                                                   # late chunking: the model reads the whole document at once, only then the word vectors of each piece are averaged
    net, tok, names = _onnx("minilm"); out = []; ids = lambda t: (lambda e: [i for i, m in zip(e.ids, e.attention_mask) if m][1:-1])(tok.encode(t))
    for n in docs:
        parts = [ids(docs[n][0] + ".")] + [ids(c[3]) for c in C if c[0] == n]; x = np.array([[101] + sum(parts, []) + [102]], dtype=np.int64); h = net.run(None, {k: v for k, v in (("input_ids", x), ("attention_mask", np.ones_like(x)), ("token_type_ids", np.zeros_like(x))) if k in names})[0][0]; at = 1 + len(parts[0])
        for p in parts[1:]: v = h[at:at + len(p)].mean(0); out.append(v / np.linalg.norm(v)); at += len(p)
    return np.stack(out).astype(np.float32)
def test(V, give, model="bge", words=100):
    f, rr = 0, 0
    for q, pat, src, _ in KNOWN:
        o = np.argsort(-(V @ embed([q], model, "query")[0])); good = lambda t: right(t, pat) and any(w in t for w in key[q]); hits, n, seen = [], 0, set()
        for i in o:
            t = give(C[i])
            if t in seen: continue                                            # the same section only once
            if hits and n + len(t.split()) > words: break
            seen.add(t); hits.append(t); n += len(t.split())
        f += any(map(good, hits)); rank = next((r for r, i in enumerate(o, 1) if C[i][0] in {s.split("#")[0] for s in src} and good(C[i][3])), None); rr += 1 / rank if rank else 0
    return f, rr / len(KNOWN)
if __name__ == "__main__":
    print(f"{len(C)} pieces of up to {SIZE} words. Searched with → handed over         found among 100 words (of 51)   mean of 1/rank")
    piece = lambda c: c[3]
    for name, texts, give in (("the piece alone", [c[3] for c in C], piece), ("title + piece", [f"{docs[c[0]][0]}: {c[3]}" for c in C], piece), ("title + heading + piece", [f"{docs[c[0]][0]}: {c[1]}\n{c[3]}" for c in C], piece), ("sentence by a model + piece", [context(c[0], c[3]) + " " + c[3] for c in C], piece), ("title + heading → whole section", [f"{docs[c[0]][0]}: {c[1]}\n{c[3]}" for c in C], lambda c: c[2])): f, m = test(embed(texts), give); print(f"{name:36} {f:20} {m:30.2f}")
    for name, V in (("MiniLM: the piece alone", embed([c[3] for c in C], "minilm")), ("MiniLM: late chunking", late())): f, m = test(V, piece, "minilm"); print(f"{name:36} {f:20} {m:30.2f}")
    i = next(k for k, c in enumerate(C) if c[0] == "manual-mx-210" and "E2" in c[3]); print("\npiece:  ", C[i][3][:90].replace("\n", " "), "\nmodel:  ", context(C[i][0], C[i][3]))
