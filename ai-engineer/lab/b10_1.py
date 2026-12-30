# Purpose: step 1: an inverted index. For every word, the list of documents it's in and how often. Built over 100,000 texts, then compared with going through all the texts for every question.
import re, time, numpy as np
from collections import Counter, defaultdict
WORD = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")          # "MX-410" and "P-4410" stay one word
def words(text, stem=False): w = WORD.findall(text.lower()); return [re.sub(r"(?<=[a-z]{3})(es|s|ing|ed)$", "", x) for x in w] if stem else w
class Index:
    def __init__(s, texts, stem=False):
        s.stem, s.N, post = stem, len(texts), defaultdict(list); s.len = np.zeros(len(texts), np.int32)
        for i, t in enumerate(texts):
            c = Counter(words(t, stem)); s.len[i] = sum(c.values())
            for w, n in c.items(): post[w].append((i, n))
        s.post = {w: (np.array([d for d, _ in p], np.int32), np.array([n for _, n in p], np.int32)) for w, p in post.items()}; s.avg = s.len.mean()          # two arrays per word: which documents, how often
    def having(s, query): q = [w for w in dict.fromkeys(words(query, s.stem)) if w in s.post]; return np.unique(np.concatenate([s.post[w][0] for w in q])) if q else np.array([], np.int32)
def docstrings(n):
    import ast, glob, os, warnings; warnings.simplefilter("ignore"); out = []
    for f in sorted(glob.glob(os.path.dirname(os.__file__) + "/**/*.py", recursive=True)):
        try: T = ast.parse(open(f, encoding="utf8").read())
        except Exception: continue
        out += [d for x in ast.walk(T) if isinstance(x, (ast.FunctionDef, ast.ClassDef)) and (d := ast.get_docstring(x)) and len(d) > 40]
        if len(out) > n: break
    return list(dict.fromkeys(out))[:n]
if __name__ == "__main__":
    D = docstrings(100_000); t = time.perf_counter(); ix = Index(D); t = time.perf_counter() - t; n = sum(len(p[0]) for p in ix.post.values()); print(f"{len(D):,} texts, {ix.len.sum():,} words, {len(ix.post):,} different ones; built in {t:.0f} s; {n:,} entries = {n * 8 / 1e6:.0f} MB as two arrays")
    for q in ("parse a url", "timezone offset", "raise ValueError if the socket is closed"):
        t = time.perf_counter(); a = ix.having(q); t1 = time.perf_counter() - t; W = set(words(q)); t = time.perf_counter(); b = [i for i, x in enumerate(D) if W & set(words(x))]; t2 = time.perf_counter() - t; assert list(a) == b; print(f"{q!r:44} {len(a):6,} texts have one of the words: index {t1 * 1000:5.1f} ms, going through everything {t2 * 1000:6.0f} ms")
    df = sorted(((len(p[0]), w) for w, p in ix.post.items()), reverse=True); print("\nin the most texts:", ", ".join(f"{w} ({k / len(D):.0%})" for k, w in df[:6]), "| only in one text:", sum(k == 1 for k, _ in df), "words")
