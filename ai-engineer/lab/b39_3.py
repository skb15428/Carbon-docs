# Purpose: step 3: the numbers you must know. For each project, the numbers in its write-up's tables as flash cards, then a consistency check: does each number in the project's interview-kit answer (on its book page) appear in the write-up too? Telling the same numbers everywhere is part of being believed.
import re
from bookdata import load
from projects import ALL
norm = lambda x: x.replace(",", "").rstrip(".%")
P = {t["n"]: t for t in load()}
for k, page in (("b33", "B33"), ("b34", "B34"), ("b35", "B35")):
    p = ALL[k]; cards = [(r[0], " · ".join(r[1:])) for r in p["rows"] if any(re.match(r"[₹\d(]", c) for c in r[1:])]
    kit = P[page]["page"]["kit"]["say"]; said = {norm(n) for n in re.findall(r"\d[\d,]*\.?\d*%?", kit)}
    have = {norm(n) for n in re.findall(r"\d[\d,]*\.?\d*%?", p["text"])}; small = {n for n in said if n.isdigit() and int(n) <= 10}
    miss = sorted(said - have - small, key=lambda x: float(x) if re.fullmatch(r"[\d.]+", x) else 0)
    print(f"{p['name']}: {len(cards)} table rows to know; e.g. " + "; ".join(f"{a} = {b}" for a, b in cards[:3]))
    print(f"  kit answer: {len(said)} distinct numbers, {len(said & have)} also in the write-up, {len(small - have)} small counts; not in the write-up: {', '.join(miss) or 'none'}")
print("\nnumbers in the kit answer but not the write-up are fine if they come from the build's other runs; know where each comes from")
