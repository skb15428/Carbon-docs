# Purpose: step 4: what failed. Each project's “What didn't work” section split into its failures: how many, how many carry a number, and how many say what was changed because of it. Interviewers dig hardest here, and a failure with its number and its fix is the strongest part of a deep dive.
import re
from projects import ALL
for k, p in ALL.items():
    if k == "b36": continue                                                  # the open-source PR has no failure section yet: it hasn't met review
    F = [s.strip() for s in re.split(r"(?<=[.;])\s+", p["sec"].get("What didn't work", "")) if len(s.split()) > 3]
    num = [f for f in F if re.search(r"\d", f)]; fix = [f for f in F if re.search(r"\b(so|replaced|instead|until|kept|now)\b", f, re.I)]
    print(f"{p['name']}: {len(F)} failure{'s' if len(F) != 1 else ''} named, {len(num)} with a number, {len(fix)} saying what changed")
    for f in F: print(f"   {'#' if f in num else ' '}{'→' if f in fix else ' '} {f[:150]}")
print("\n# = has a number   → = says what was done about it (a keyword check, so read the sentence too)")
print("tell a failure as: what you expected, what happened (with the number), why, and what you changed; never as bad luck")
