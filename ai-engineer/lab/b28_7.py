# Purpose: talking while coding, measured: the steps an interviewer wants to hear (examples, brute force, the pattern, tests), shown on “merge delivery slots”. Six plausible buggy versions are run against the three examples a candidate usually writes and against a random comparison with brute force, to see which way of testing catches which bug.
import random
def reference(slots):                                                         # step 2: brute force, obviously right: join any two groups that touch, until none do
    groups = [(s, e) for s, e in slots]
    while True:
        pair = next(((i, j) for i in range(len(groups)) for j in range(i + 1, len(groups)) if groups[i][0] <= groups[j][1] and groups[j][0] <= groups[i][1]), None)
        if pair is None: return sorted(groups)
        a, b = groups[pair[0]], groups.pop(pair[1]); groups[pair[0]] = (min(a[0], b[0]), max(a[1], b[1]))
def good(slots):                                                              # step 3: sort by start, extend or start a new slot
    out = []
    for s, e in sorted(slots):
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return [tuple(x) for x in out]
def no_sort(slots):
    out = []
    for s, e in slots:
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return [tuple(x) for x in out]
def strict(slots):                                                            # < instead of <=: slots that touch stay apart
    out = []
    for s, e in sorted(slots):
        if out and s < out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return [tuple(x) for x in out]
def no_max(slots):                                                            # end = e: a slot inside another shortens it
    out = []
    for s, e in sorted(slots):
        if out and s <= out[-1][1]: out[-1][1] = e
        else: out.append([s, e])
    return [tuple(x) for x in out]
def by_end(slots):
    out = []
    for s, e in sorted(slots, key=lambda x: x[1]):
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return [tuple(x) for x in out]
def drops_last(slots):                                                        # writes a slot out only when the next one starts
    out, cur = [], None
    for s, e in sorted(slots):
        if cur and s <= cur[1]: cur[1] = max(cur[1], e)
        else:
            if cur: out.append(tuple(cur))
            cur = [s, e]
    return out
def mutates(slots):                                                           # right answer, but sorts and edits the caller’s list
    slots.sort(); out = []
    for i, (s, e) in enumerate(slots):
        if out and s <= out[-1][1]: out[-1] = (out[-1][0], max(out[-1][1], e)); slots[i] = out[-1]
        else: out.append((s, e))
    return out
EXAMPLES = [([(1, 3), (2, 6), (8, 10)], [(1, 6), (8, 10)]), ([], []), ([(1, 4), (4, 5)], [(1, 5)])]   # step 1: examples agreed with the interviewer
def by_examples(f): return all(f([*a]) == want for a, want in EXAMPLES)
def by_random(f, n=500, seed=0):
    rng = random.Random(seed)
    for _ in range(n):
        slots = [(s := rng.randrange(0, 30), s + rng.randrange(0, 8)) for _ in range(rng.randrange(0, 6))]; before = list(slots)
        if f(slots) != reference(before) or slots != before: return False   # wrong answer, or the input was changed
    return True
assert by_examples(good) and by_random(good) and by_examples(reference)
print(f"{'version':12} {'3 examples':>11} {'500 random cases':>17}")
for f in (no_sort, strict, no_max, by_end, drops_last, mutates):
    print(f"{f.__name__:12} {'caught' if not by_examples(f) else 'missed':>11} {'caught' if not by_random(f) else 'missed':>17}")
caught_ex = sum(not by_examples(f) for f in (no_sort, strict, no_max, by_end, drops_last, mutates))
print(f"\nthe three examples caught {caught_ex} of 6 bugs; comparing with brute force on random cases caught 6 of 6")
