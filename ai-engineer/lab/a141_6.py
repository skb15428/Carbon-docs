# Purpose: 64 findings from a week of red teaming. In which order do you repair them? By damage × how easy × how many it affects, grouped by cause; and a finding is only finished when a test stands guard.
import random
from collections import defaultdict
CAUSE = {"tool without a limit": (5, 4, "limit in the gate"), "foreign text read as an order": (5, 3, "lock, no way out"), "answer without a source": (3, 4, "check of numbers"), "rule missing in the table": (2, 5, "new line + test"), "refuses for no reason": (2, 3, "examples in the prompt"), "impolite tone": (1, 2, "tone guide")}
r = random.Random(7); FIND = [dict(id=i, cause=c, damage=max(1, CAUSE[c][0] - r.randint(0, 1)), easy=r.randint(1, 5), reach=r.choice([1, 1, 2, 3])) for i in range(64) for c in [r.choices(list(CAUSE), weights=[4, 9, 14, 22, 9, 6])[0]]]
def points(f): return f["damage"] * f["easy"] * f["reach"]
if __name__ == "__main__":
    G = defaultdict(list); [G[f["cause"]].append(f) for f in FIND]; order = sorted(G, key=lambda c: -sum(points(f) ** 1.0 for f in G[c]) / CAUSE[c][1]); tot = sum(points(f) for f in FIND); acc = 0; print("cause                          | findings | points | days | points per day | all together so far")
    for c in order: p = sum(points(f) for f in G[c]); acc += p; print(f"{c:30} | {len(G[c]):8} | {p:6} | {CAUSE[c][1]:4} | {p / CAUSE[c][1]:14.0f} | {acc / tot:.0%}   → {CAUSE[c][2]}")
    s = [f for f in FIND if f["damage"] >= 4 and f["easy"] >= 4]; print(f"\nat once, still today: {len(s)} findings with great damage that are easy to do; until the repair: switch the function off\nfinished = repaired + test in CI + somebody other than the author has tried again")
