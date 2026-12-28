# Purpose: making the keyword side better, step by step: filler words out, endings off, and related words added to each passage (the idea behind learned sparse search such as SPLADE). Then merged with the vectors again.
import re, numpy as np, spacy
import a62_1
from a62_1 import BM25
from a62_2 import place, rrf
from rag import KNOWN, P, PUBLIC, TEXTS, V, embed
FILL = set("a an the is are was be been do does did i you we they it my your our me us how what which when where who can could may must have has had to of in on at by for from with and or if not no this that there here so as up out into about after before will would s t much many long".split())
raw = a62_1.words
def stem(w):                                                                  # a very small stemmer: warranties, warranty -> warranti; sending, sent stay different
    if re.search(r"\d", w): return w
    for a, b in (("ies", "y"), ("sses", "ss"), ("ing", ""), ("ed", ""), ("es", "e"), ("s", ""), ("e", "")):
        if w.endswith(a) and len(w) - len(a) >= 3 and not w.endswith("ss"): return w[:-len(a)] + b
    return w
neat = lambda t: [stem(w) for w in raw(t) if w not in FILL]
nlp = spacy.load("en_core_web_md", exclude=["tagger", "parser", "ner", "lemmatizer", "attribute_ruler", "tok2vec"])
asked = sorted({w for q, *_ in KNOWN for w in raw(q)} | {w for t in TEXTS for w in raw(t)}); has = [w for w in asked if nlp.vocab[w].has_vector and w not in FILL and w.isalpha()]; M = np.stack([nlp.vocab[w].vector for w in has]); M /= np.linalg.norm(M, axis=1, keepdims=True); sim = M @ M.T
near = {w: [has[j] for j in np.argsort(-sim[i])[1:6] if sim[i, j] > .55] for i, w in enumerate(has)}
def expanded(t): w = [x for x in raw(t) if x not in FILL]; return " ".join(w * 3 + [n for x in dict.fromkeys(w) for n in near.get(x, [])])                      # own words count three times, related ones once
sem = [np.where(PUBLIC, V @ embed([q], kind="query")[0], -9) for q, *_ in KNOWN]; gold = [[i for i, p in enumerate(P) if p[0] in s] for _, _, s, _ in KNOWN]
def test(name, texts, words):
    a62_1.words = words; bm = BM25(texts); S = [np.where(PUBLIC, bm.scores(q), -9) for q, *_ in KNOWN]; a62_1.words = raw
    r = [place(s, g) for s, g in zip(S, gold)]; h = [place(rrf(s, v), g) for s, v, g in zip(S, sem, gold)]; h2 = [place(rrf(s, v) + 1 * rrf(v), g) for s, v, g in zip(S, sem, gold)]
    print(f"{name:34} " + " | ".join(f"{np.mean([1 / x for x in y]):.2f}  {sum(x <= 4 for x in y):2} of 51" for y in (r, h, h2)))
if __name__ == "__main__":
    print(f"{'1/rank and among the first 4':34} keywords alone  | + vectors (RRF) | vectors counted twice")
    test("words as they are", TEXTS, raw); test("+ no filler words, endings off", TEXTS, neat); test("+ related words in each passage", [expanded(t) for t in TEXTS], neat)
    r = [place(v, g) for v, g in zip(sem, gold)]; print(f"{'vectors alone':34} {np.mean([1 / x for x in r]):.2f}  {sum(x <= 4 for x in r)} of 51"); print("\nrelated words: ", {w: near.get(w) for w in ("refund", "blender", "guarantee", "courier")})
