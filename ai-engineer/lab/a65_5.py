# Purpose: quoting instead of paraphrasing. The model copies the sentence that contains the answer; the program checks letter by letter whether it really stands there, and only then shows it. What's left of the errors?
import re
from lab import ask
from rag import DOCS, KNOWN, NONE, answer, refused, right, search, sources
squeeze = lambda t: re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()
RULE = "You copy sentences from sources word for word and never write anything of your own. If no source contains the answer, reply only with the word none."
def quote(q, H): return ask(f"Sources:\n{sources(H)}\n\nQuestion: {q}\n\nCopy the one sentence or table row that answers the question.", RULE, max_tokens=90)
def guarded(q):
    H = search(q); raw = quote(q, H); heads = {squeeze(f"{x}{h[2]}") for h in H for x in ("", DOCS[h[1]][0] + " ")}; lines = [re.sub(r"^\[\d\]\s*", "", l).strip(' "“”') for l in raw.split("\n")]
    lines = [l for l in lines if squeeze(l) and squeeze(l) not in heads]      # a heading alone isn't a quote
    if not lines or squeeze(raw) == "none": return "none", None, raw
    real = [(l, h) for l in lines for h in H if squeeze(l) in squeeze(h[3]) and len(squeeze(l)) > 12][:2]                                                     # exactly there, apart from punctuation?
    return ("quoted", real[0][1], " ".join(l for l, _ in real)) if real else ("invented", None, lines[0])
K, N = [guarded(x[0]) for x in KNOWN], [guarded(x[0]) for x in NONE]; good = [right(c, x[1]) for (_, _, c), x in zip(K, KNOWN)]
print(f"51 questions with an answer:   {sum(s == 'quoted' for s, *_ in K)} real quotes, {sum(s == 'invented' for s, *_ in K)} not found word for word, {sum(s == 'none' for s, *_ in K)} “none”")
print(f"  right answer in a real quote: {sum(g and s == 'quoted' for g, (s, *_) in zip(good, K))}, wrong place quoted: {sum(not g and s == 'quoted' for g, (s, *_) in zip(good, K))}, from the right page: {sum(p is not None and p[0] in x[2] for (_, p, _), x in zip(K, KNOWN))}")
print(f"9 questions without an answer: “none” {sum(s == 'none' for s, *_ in N)}, quoted something all the same {sum(s == 'quoted' for s, *_ in N)}"); P = [answer(x[0], search(x[0])) for x in KNOWN]
print(f"for comparison, in its own words: right {sum(right(a, x[1]) for a, x in zip(P, KNOWN))}, wrong and shown {sum(not right(a, x[1]) and not refused(a) for a, x in zip(P, KNOWN))}, “I don't know” {sum(map(refused, P))}")
for x, (s, p, c) in zip(KNOWN, K):
    if s == "invented": print(f"\nnot word for word: {x[0]}\n  {c[:120]!r}"); break
