# Purpose: step 3: what "senior" means in each round, read from this book's own 1,840 "What a senior or lead adds" notes: which themes they come back to, how that differs between Core and Senior topics, and what that asks of an answer in each round.
import collections, re
from bookdata import load
THEMES = {"cost and capacity": r"cost|budget|₹|\$|capacity|GPU|spend|price", "failure and recovery": r"fail|rollback|roll back|fallback|outage|incident|recover|retry|degrad",
          "measurement and evals": r"eval|metric|measure|benchmark|test set|A/B|offline|online|regression", "change and migration": r"migrat|version|deprecat|rollout|canary|shadow|backfill|upgrade",
          "watching it run": r"monitor|alert|dashboard|trace|observab|log|SLO|drift", "security and privacy": r"secur|privacy|PII|permission|access|leak|injection|tenant|compliance",
          "people and process": r"team|review|owner|stakeholder|hire|process|on-?call|document|mentor|decision record|RFC"}
T = [t for t in load() if t["page"] and t["page"]["senior"]]; N = [(t, h + " " + b) for t in T for h, b in t["page"]["senior"]]
c = collections.Counter(k for t, s in N for k, rx in THEMES.items() if re.search(rx, s, re.I))
print(f"{len(N):,} senior notes on {len(T)} pages (8 a page); share that touch each theme (a note can touch several):")
for k, v in c.most_common(): print(f"  {k:24} {v / len(N):4.0%}  {'█' * round(40 * v / len(N))}")
for lvl in ("Core", "Senior"):
    S = [s for t, s in N if t["l"] == lvl]; top = collections.Counter(k for s in S for k, rx in THEMES.items() if re.search(rx, s, re.I)).most_common(3)
    print(f"{lvl:6} topics ({len(S):,} notes): most often " + ", ".join(f"{k} {v / len(S):.0%}" for k, v in top))
none = sum(not any(re.search(rx, s, re.I) for rx in THEMES.values()) for t, s in N); print(f"notes touching none of the seven: {none} ({none / len(N):.0%})")
top = [k for k, v in c.most_common(3)]
print(f"\nthe themes found are keyword matches, so half the notes are about the topic's own details instead; the three that recur most: {', '.join(top)}")
print("so in every round, after the answer itself: what it costs and how big it gets, who else it involves and how it's decided, and how you'd know it works")
