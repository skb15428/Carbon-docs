# Purpose: the exercise. Fit the agent project's opening into a 4-minute plan: problem 30 s, options 45, decision 45, result 45, the main failure 45, what's next 30. Count each part's words from the write-up and story, and say which parts to grow or cut.
from b39_2 import STORY
from projects import ALL
PLAN = [("Problem", 30), ("Options", 45), ("Decision", 45), ("Result", 45), ("Failure", 45), ("Next", 30)]
s = dict(zip(STORY["b34"][::2], STORY["b34"][1::2])); s["Failure"] = ALL["b34"]["sec"]["What didn't work"].split(";")[0]; s["Next"] = ALL["b34"]["sec"]["Next"]
total = 0
for part, sec in PLAN:
    w = len(s[part].split()); need = sec * 150 // 60; total += w
    verdict = "about right" if abs(w - need) <= need * .3 else ("grow it: add why, or a number" if w < need else "cut it")
    print(f"  {part:9} {sec:3} s holds ~{need:3} words; written {w:3}: {verdict}")
print(f"\nwritten: {total} words, {total / 150 * 60:.0f} s against a plan of {sum(p[1] for p in PLAN)} s; the short parts are where to add the reasoning in your own words")
