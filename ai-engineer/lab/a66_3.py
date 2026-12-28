# Purpose: how do agents look things up in files? With grep and reading, without any index, as in coding agents. Compares three tools on the 51 questions: exact words (grep), keywords with ranking (BM25), meaning (vectors). And: what do they need in preparation?
import re, time, numpy as np
from a62_1 import BM25
from a62_4 import FILL, raw, stem
from rag import DOCS, KNOWN, P, PUBLIC, TEXTS, V, embed
FILES = {f"{n}.md": f"# {d[0]}\n{d[3]}" for n, d in DOCS.items() if d[2] == "all" and n != "returns-2025"}
def grep(word): return [(f, l) for f, t in FILES.items() for l in t.split("\n") if re.search(re.escape(word), l, re.I)]                                           # like: grep -i word *.md
def grep_agent(q, tries=4):                                                   # as an agent would do it: rare-looking words first, read the file in which most of them occur
    w = sorted({stem(x) for x in raw(q) if x not in FILL and len(x) > 1}, key=lambda x: (not re.search(r"\d", x), -len(x)))[:tries]; votes = {}
    for x in w:
        hits = grep(x)
        for f in {f for f, _ in hits}: votes[f] = votes.get(f, 0) + 1 / len({f for f, _ in hits})                                                               # a word that's only in one file counts most
    return max(votes, key=votes.get) if votes else None
bm = BM25(TEXTS); hide = lambda s: np.where(PUBLIC, s, -9.); tools = {"grep, 4 words, no index": lambda q: grep_agent(q), "BM25": lambda q: P[int(np.argmax(hide(bm.scores(q))))][1] + ".md", "vectors": lambda q: P[int(np.argmax(hide(V @ embed([q], kind="query")[0])))][1] + ".md"}
print("right file first (of 51)     all | everyday words | with a code | table")
for n, f in tools.items():
    ok = [f(x[0]) in {s.split("#")[0] + ".md" for s in x[2]} for x in KNOWN]; part = lambda k: sum(o for o, x in zip(ok, KNOWN) if x[3] == k); print(f"{n:28} {sum(ok):3} | {part('plain'):7} of 32 | {part('code'):6} of 9 | {part('table')} of 8")
print("\ngrep P-9001:", [f"{f}: {l[:60]}" for f, l in grep("P-9001")]); t = time.time(); [grep("filter") for _ in range(100)]; print(f"one grep through {len(FILES)} files: {(time.time() - t) * 10:.2f} ms; nothing to prepare, always up to date")
