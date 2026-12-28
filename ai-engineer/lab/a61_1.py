# Purpose: chunk size with numbers. The whole handbook as one text, cut into pieces of different size and in three ways; then: is the answer among about 400 words of hits? How clear is the best hit? And does the small model answer?
import re, sys, numpy as np
from lab import embed
from rag import DOCS, KNOWN, SYSTEM, ask, right
docs = {n: (d[0], d[3]) for n, d in DOCS.items() if d[2] == "all" and n != "returns-2025"}
def fixed(text, size, overlap=0): w = text.split(" "); return [" ".join(w[i:i + size]) for i in range(0, max(1, len(w) - overlap), size - overlap)]                       # scissors every n words, no matter where
def recursive(text, size, seps=("\n## ", "\n", ". ", " ")):                    # first at headings, then at lines, then at sentences, only as an emergency between words
    if len(text.split()) <= size or not seps: return [text]
    parts, out, cur = text.split(seps[0]), [], ""
    for p in parts:
        new = cur + (seps[0] if cur else "") + p
        if len(new.split()) <= size: cur = new; continue
        if cur: out.append(cur)
        cur = ""; sub = recursive(p, size, seps[1:]); out += sub[:-1]; cur = sub[-1]
    return out + [cur]
def by_heading(text, size): return [p.strip() for part in ("\n" + text).split("\n## ") if part.strip() for p in recursive("## " + part, size)]                       # never two headings in one piece
WAYS = {"fixed": fixed, "recursive": recursive, "headings": by_heading}
def build(way, size, title=False, **kw): return [((docs[n][0] + ": " if title else "") + c.strip()) for n in docs for c in WAYS[way](docs[n][1], size, **kw) if c.strip()]
def test(chunks, words=400, llm=False):
    V = embed(chunks); f = a = 0; first = []
    for q, pat, src, _ in KNOWN:
        o = np.argsort(-(V @ embed([q], kind="query")[0])); hits, n = [], 0
        for i in o:                                                           # as many pieces as fit into the same number of words: fair for small and large
            if hits and n + len(chunks[i].split()) > words: break
            hits.append(chunks[i]); n += len(chunks[i].split())
        f += any(right(h, pat) and any(w in h for w in key[q]) for h in hits)
        if llm: s = "\n\n".join(f"[{i + 1}] {h}" for i, h in enumerate(hits)); a += right(ask(f"Question: {q}\n\nSources:\n{s}\n\nQuestion: {q}\nAnswer in one short sentence with the exact numbers from the sources.", SYSTEM, max_tokens=80), pat)
    return f, a
from rag import P
text = {p[0]: p[3] for p in P}; key = {}                                       # the line that contains the answer: a hit only counts if it has this line's beginning
for q, pat, src, _ in KNOWN: L = [re.sub(r"^[|\s]+", "", l)[:28] for s in src for l in re.split(r"\n|(?<=\.) ", text[s]) if right(l, [pat[0]])] or [text[src[0]][:20]]; key[q] = L
if __name__ == "__main__":
    print("words per piece |      fixed      recursive       headings   (answer among 150 words of hits, of 51)")
    for size in (15, 30, 60, 120, 300): print(f"{size:15} | " + "  ".join(f"{len(c := build(w, size)):4} pcs {test(c, 150)[0]:3}" for w in WAYS))
