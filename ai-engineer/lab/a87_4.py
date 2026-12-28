# Purpose: autocomplete in the middle of the code. How much does it help to know not only what stands before the cursor but also what comes after it? A tiny autocomplete made of nothing but counting: it has read Python's library and suggests the line that stood most often at such a place. Tested on 30 files it hasn't read.
import glob, os, random, sysconfig
from collections import Counter, defaultdict
LIB = sysconfig.get_paths()["stdlib"]; F = sorted(f for f in glob.glob(LIB + "/**/*.py", recursive=True) if not any(x in f for x in ("site-packages", "dist-packages", "/test", "idlelib", "encodings", "config-"))); random.Random(1).shuffle(F); NEW, READ = F[:30], F[30:]
lines = lambda f: [l.rstrip() for l in open(f, encoding="utf8", errors="ignore") if l.strip() and not l.strip().startswith("#")]
one, two, sides = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)          # what followed one line, two lines, what stood between two lines
for f in READ:
    L = lines(f)
    for a, b, c, d in zip(["", *L], ["", "", *L], L, L[1:] + [""]): one[a][c] += 1; two[b, a][c] += 1; sides[a, d][c] += 1
def guess(*tables): return next((t.most_common(1)[0][0] for t in tables if t), None)
R = {"one line before": [0, 0], "two lines before": [0, 0], "one before, one after": [0, 0]}; total = 0; show = []
for f in NEW:
    L = lines(f)
    for i in range(2, len(L) - 1):
        if len(L[i].strip()) < 6: continue
        total += 1; a, b, c, d = L[i - 1], L[i - 2], L[i], L[i + 1]; g = {"one line before": guess(one.get(a)), "two lines before": guess(two.get((b, a))), "one before, one after": guess(sides.get((a, d)))}
        for k, x in g.items(): R[k][0] += x is not None; R[k][1] += x == c
        if g["one before, one after"] == c != g["one line before"] and g["one line before"] and len(show) < 60: show.append((a.strip(), g["one line before"].strip(), c.strip(), d.strip()))
print(f"{len(READ)} files read, {total:,} gaps in {len(NEW)} new files\n{'knows':26} has a suggestion | of these exactly right"); [print(f"{k:26} {n / total:12.0%}     | {r / n:10.0%}") for k, (n, r) in R.items()]
print("\nfor example:"); [print(f"  {a[:44]:46}\n    ▮ from the beginning alone: {g[:40]:42} with the end: {c[:44]}\n  {d[:44]}") for a, g, c, d in random.Random(4).sample(show, 3)]
