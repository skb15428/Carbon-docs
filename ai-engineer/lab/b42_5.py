# Purpose: step 5: tracking weak spots across mocks. Example scores (invented, 1 to 4) for eight skills over six mocks; the average of the last three and the trend for each; the skills below the bar; and the book pages to revisit for each, before the next mock focuses on them.
import numpy as np
from bookdata import load
SCORES = {"numbers in design": [2, 2, 3, 3, 3, 4], "evals in design": [2, 2, 2, 3, 2, 2], "failures and safety": [1, 2, 2, 2, 3, 3], "coding: correct first": [3, 3, 4, 4, 4, 4],
          "coding: edge cases": [2, 2, 2, 2, 3, 2], "debugging method": [2, 3, 3, 3, 4, 3], "project: numbers, limits": [3, 3, 3, 4, 4, 4], "stories: I and a number": [2, 3, 3, 3, 3, 4]}
PAGES = {"evals in design": ["89", "90", "95"], "failures and safety": ["137", "138", "141"], "coding: edge cases": ["28", "B4", "B30"], "numbers in design": ["105", "122"], "debugging method": ["72", "22"]}
title = {t["n"]: t["t"] for t in load()}; BAR = 3.0
print(f"{'skill':26}{'scores':>20}{'last 3':>8}{'trend':>8}")
weak = []
for k, v in SCORES.items():
    last = np.mean(v[-3:]); slope = np.polyfit(range(len(v)), v, 1)[0]; flag = last < BAR
    print(f"{k:26}{' '.join(map(str, v)):>20}{last:8.2f}{slope:+8.2f}  {'below the bar' if flag else ''}")
    if flag: weak.append((last, slope, k))
weak.sort()
print(f"\nbelow {BAR} over the last three mocks: {len(weak)}; weakest first (ties: the flatter trend first):")
for last, slope, k in sorted(weak, key=lambda x: (x[0], x[1])):
    print(f"  {k} ({last:.2f}, trend {slope:+.2f}): revisit " + "; ".join(f"{n} {title[n]}" for n in PAGES.get(k, [])))
print("the next mock spends its deep dive on the weakest skill; a skill leaves the list after three mocks at 3 or more")
