# Purpose: choosing by measurement: six ways of cutting, always with the same amount of text for the model (about 150 words). What counts in the end is the right answer, not only the hit.
from a61_1 import build, test
print("way of cutting                     pieces   answer among the hits   answered right (of 51)")
for name, way, size, kw in (("scissors, 30 words", "fixed", 30, {}), ("scissors, 120 words", "fixed", 120, {}), ("scissors, 120, 30 overlapping", "fixed", 120, {"overlap": 30}), ("recursive, 30 words", "recursive", 30, {}), ("recursive, 30, title in front", "recursive", 30, {"title": True}), ("by headings, title in front", "headings", 120, {"title": True})):
    c = build(way, size, **kw); f, a = test(c, 150, llm=True); print(f"{name:34} {len(c):6} {f:15} {a:24}")
