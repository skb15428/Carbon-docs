# Purpose: step 2: 30-second and 2-minute answers. A 30-second answer holds about 75 spoken words, a 2-minute one about 300. A small function cuts a page's 2-minute kit answer down to 30 seconds by keeping the opening and then the sentences that carry a number or a trade-off, in their original order.
import re
from bookdata import load, words
WPM = 150; BUDGET = {30: WPM // 2, 120: 2 * WPM}
def sentences(t): return [s.strip() for s in re.split(r"(?<=[.!?])\s+", re.sub(r"<[^>]+>", "", t)) if s.strip()]
def score(s): return 2 * bool(re.search(r"\d", s)) + bool(re.search(r"\b(but|instead|so|because|cost|faster|slower|cheaper)\b", s, re.I))
def fit(text, seconds):                                                       # the opening sentence, then the most useful sentences that fit, in order
    S = sentences(text); keep = {0}; n = words(S[0]); limit = seconds * WPM // 60
    for i in sorted(range(1, len(S)), key=lambda i: (-score(S[i]), i)):
        if n + words(S[i]) <= limit: keep.add(i); n += words(S[i])
    return " ".join(S[i] for i in sorted(keep)), n
P = {t["n"]: t for t in load()}
print(f"word budgets at {WPM} words a minute: 30 seconds ≈ {BUDGET[30]} words, 2 minutes ≈ {BUDGET[120]} words\n")
for n in ("36", "129", "109"):
    t = P[n]; full = t["page"]["kit"]["say"]; short, w = fit(full, 30)
    print(f"{n} {t['t']}: the kit answer is {words(full)} words ({words(full) / WPM * 60:.0f} s); the 30-second cut keeps {w} words ({w / WPM * 60:.0f} s):\n  “{short}”\n")
print("to grow a 30-second answer to 2 minutes, add in this order: an example with a number, the trade-off, when it fails, what you'd measure")
