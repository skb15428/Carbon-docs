# Purpose: step 3: numbers to know by heart, taken from the cheat-sheet tiles of Volumes 1–3: which tiles are numbers, what kinds of number they are, and a deck of 60 spread over every module, written out to quiz yourself (the meaning shown, the number hidden).
import collections, random, re
from bookdata import load
KIND = [("time", r"\b(ms|µs|ns|s|min|sec|seconds?|hours?|days?)\b"), ("memory and size", r"\b(GB|MB|KB|TB|bytes?|bits?|B)\b"), ("money", r"₹|\$|cents?"), ("tokens and text", r"tokens?|words?|chars?"),
        ("speed", r"/s\b|per second|tok/s|×|x\b"), ("share", r"%"), ("count", r"\d")]
T = [t for t in load() if t["volume"] <= 3 and t["page"]]; tiles = [(t["module"], t["n"], v, l) for t in T for v, l in t["page"]["tiles"]]
num = [x for x in tiles if re.search(r"\d", x[2])]; kind = lambda v, l: next(k for k, rx in KIND if re.search(rx, v + " " + l))
c = collections.Counter(kind(v, l) for *_, v, l in num)
print(f"{len(tiles):,} cheat-sheet tiles on {len(T)} pages; {len(num):,} of them are numbers ({len(num) / len(tiles):.0%}). By kind:")
for k, v in c.most_common(): print(f"  {k:16} {v:4}")
R = random.Random(383); by = collections.defaultdict(list)
for x in num: by[x[0]].append(x)
deck = []
for m in sorted(by, key=lambda m: [int(p) for p in m.split(".")]): deck += R.sample(by[m], min(len(by[m]), 3))
deck = sorted(R.sample(deck, 60), key=lambda x: ([int(p) for p in x[0].split(".")], x[1]))
print(f"\na deck of {len(deck)}, at most 3 a module before sampling; a few:")
for m, n, v, l in deck[::10]: print(f"  {l:48} → {v}   (page {n})")
with open("/tmp/b38/numbers.md", "w") as f:
    f.write("# Numbers to know by heart, Volumes 1–3\n\n| meaning | number | page |\n|---|---|---|\n"); f.writelines(f"| {l} | <details><summary>show</summary>{v}</details> | {n} |\n" for m, n, v, l in deck)
print("\nwritten: /tmp/b38/numbers.md; say the number out loud before you open it, and the reason it's that size")
