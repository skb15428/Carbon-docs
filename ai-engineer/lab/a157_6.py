# Purpose: “March?” The honest answer has three dates. From the simulation of the project: how likely by when, in words that a manager can plan with. And a check of whether our earlier forecasts were any good.
import datetime as dt, numpy as np
from a157_1 import project
def day(d, start=dt.date(2027, 1, 4)):
    while d > 0: start += dt.timedelta(1); d -= start.weekday() < 5
    return f"{start.day} {start:%B}"
WORDS = {.5: "as likely as not", .8: "good: 4 of 5", .9: "I'd bet on it"}
PAST = [(.9, 1), (.9, 1), (.9, 0), (.9, 1), (.9, 0), (.9, 1), (.8, 1), (.8, 0), (.8, 0), (.8, 1), (.8, 1), (.5, 1), (.5, 0), (.5, 0), (.5, 0), (.5, 1)]          # what we said, whether it came true
if __name__ == "__main__":
    for goal in (.80, .85): t, ok = project(goal=goal); d = np.sort(np.where(ok, t, np.inf)); q = lambda p: d[int(p * len(d))]; print(f"goal {goal:.0%}: " + "; ".join(f"{int(p * 100)}% by {day(q(p)) if np.isfinite(q(p)) else 'nobody knows, perhaps never'} ({w})" for p, w in WORDS.items())); print(f"          by 31 March: {(d <= 62).mean():.0%}\n")
    print("our last 16 forecasts:"); [print(f"   said {p:.0%}: came true in {sum(o for q, o in PAST if q == p)} of {len([1 for q, _ in PAST if q == p])}") for p in (.9, .8, .5)]; print("→ our “90%” is really about 70: from now on say 70, or add a third to the time")
