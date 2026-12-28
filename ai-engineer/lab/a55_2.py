# Purpose: which search model fits your own data? 24 questions in everyday words against Python's handbook (381 passages). Compares keyword search, averaged word vectors and two real embedding models: is the right passage among the first 5, and how high up?
import collections, math, re, numpy as np, spacy
from pydoc_data.topics import topics
from lab import embed                                                        # small local models, see lab.py
docs = [(name, " ".join(text.split()[i:i + 120])) for name, text in topics.items() for i in range(0, min(len(text.split()), 1500), 120) if len(text.split()[i:i + 120]) > 30]
QUESTIONS = """for: repeat something for every element|while: keep going as long as a condition holds|if: do something only when a test is true|try: catch an error and clean up afterwards|raise: throw an error yourself|import: load code from another file|lambda: a tiny function without a name|class: describe your own kind of object|del: remove a variable or list element|assert: stop if something isn't as expected|break: leave a loop early|continue: skip to the next round of a loop|return: give back a result from a function|with: open a file and make sure it gets closed|global: change a variable outside the function|yield: hand out values one at a time|slicings: take a part of a list|formatstrings: put numbers into text with two decimals|debugger: go through a program step by step|bltin-null-object: what does nothing evaluate to|comparisons: check whether two things are equal|power: raise a number to an exponent|dict: a table of keys and values|pass: do nothing at all""".split("|")
QS = [q.split(": ", 1) for q in QUESTIONS]; T = [t for _, t in docs]; words = lambda t: re.findall(r"[a-z_]+", t.lower())
D = [collections.Counter(words(t)) for t in T]; df = collections.Counter(w for d in D for w in d); N, avg = len(D), sum(sum(d.values()) for d in D) / len(D)
bm25 = lambda q: np.array([sum(math.log(1 + (N - df[w] + .5) / (df[w] + .5)) * d[w] * 2.2 / (d[w] + 1.2 * (.25 + .75 * sum(d.values()) / avg)) for w in words(q)) for d in D])
nlp = spacy.load("en_core_web_md", disable=["parser", "ner", "tagger", "lemmatizer", "attribute_ruler"])
def average(t): v = np.sum([nlp.vocab[w].vector for w in words(t) if nlp.vocab[w].has_vector], 0); return v / np.linalg.norm(v)
W = np.stack([average(t) for t in T]); ways = {"keywords (BM25)": bm25, "word vectors, averaged": lambda q: W @ average(q)}
for name, m in (("MiniLM-L6 (2021, 384)", "minilm"), ("bge-small (2023, 384)", "bge")): V = embed(T, m); ways[name] = lambda q, V=V, m=m: V @ embed([q], m, "query")[0]
print(f"{len(QS)} questions, {len(docs)} passages\nway                      among the first 5 | mean of 1/rank | rank for 'give back a result from a function'")
for name, f in ways.items(): r = [next(k for k, i in enumerate(np.argsort(-f(q))) if docs[i][0] == want) + 1 for want, q in QS]; print(f"{name:24} {np.mean([x <= 5 for x in r]):17.0%} | {np.mean([1 / x for x in r]):14.2f} | {r[12]}")
