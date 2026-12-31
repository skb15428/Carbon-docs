# Purpose: exercise solution: keep the traces that matter. Head sampling keeps 10% at random when a request starts; tail sampling decides at the end and keeps every wrong, refused or slow one plus 10% of the rest.
import json, random, numpy as np
rows = json.load(open("/tmp/traces.json")); r = random.Random(0)
day = [r.choice(rows) for _ in range(2400)]                                   # a day of 2,400 requests replayed from the real traces
slow = np.percentile([x["ms"]["chat.request"] for x in rows], 95)
bad = lambda x: not x["ok"] or x["ms"]["chat.request"] > slow
head = [x for x in day if r.random() < .10]                                   # decided before anyone knows how it went
tail = [x for x in day if bad(x) or r.random() < .10]                         # decided after the last span
n_bad = sum(map(bad, day))
print(f"a day: {len(day):,} traces, {n_bad} of them wrong or slow")
for name, kept in (("keep everything", day), ("head, 10%", head), ("tail: bad + 10%", tail)):
    print(f"  {name:16}: {len(kept):5,} kept ({len(kept) / len(day):4.0%} of the storage), wrong or slow kept: {sum(map(bad, kept)):4} of {n_bad} ({sum(map(bad, kept)) / n_bad:4.0%})")
assert sum(map(bad, tail)) == n_bad and len(tail) < len(day) / 2
print("everything right")
