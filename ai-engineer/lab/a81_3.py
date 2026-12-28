# Purpose: two agents, one document. Both read the plan, think for a while, and write it back. What gets lost? Four ways of working together: simply write, check the version, split up the parts, or let one write.
import random
def play(way, agents=4, rounds=25, seed=0):
    r = random.Random(seed); doc, ver, lost, again, t = {f"part {i}": 0 for i in range(8)}, 0, 0, 0, 0.; made = 0; queue = []
    for i in range(agents): queue.append([r.random(), i, None])             # (when, who, what he has read)
    done = [0] * agents
    while queue:
        queue.sort(key=lambda q: q[0]); t, i, seen = queue.pop(0)
        if seen is None:
            if done[i] < rounds: queue.append([t + 1 + r.random() * 3, i, (ver, dict(doc), f"part {i * 2 + r.randrange(2)}" if way == "own parts" else f"part {r.randrange(8)}")])      # reads, then thinks for 1 to 4 seconds
            continue
        v, copy, part = seen
        if way == "simply write": made += 1; lost += sum(doc[p] != copy[p] for p in doc); copy[part] += 1; doc = copy; ver += 1                                                # writes the whole old copy back: everything others did meanwhile is gone
        elif way == "check version":
            if v != ver: again += 1; queue.append([t, i, None]); continue     # someone was quicker: read again, think again
            made += 1; doc[part] += 1; ver += 1
        else: made += 1; doc[part] += 1; ver += 1                            # own parts, or changes handed to one writer
        done[i] += 1; queue.append([t, i, None])
    return made, sum(doc.values()), again, t
print(f"{'4 agents, 25 changes each':28} made | still there | thought in vain | seconds")
for w in ("simply write", "check version", "own parts", "one writes, others suggest"): m, s, a, t = play(w); print(f"{w:28} {m:4} | {s:11} | {a:15} | {t:7.0f}")
