# Purpose: an interview round that allows AI tools, played out: the tool drafts “merge delivery slots” six times; each draft is checked the way a strong candidate would (the agreed examples, then 500 random cases against a brute force), the smallest failing input is found and shown, and the fix is written and re-checked. Measures how many drafts only looked done.
import random
from codegen import extract, generate
SPEC = '''def merge_slots(slots: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge delivery slots (start, end) that overlap or touch; return them sorted by start.
    merge_slots([(1, 3), (2, 6), (8, 10)]) == [(1, 6), (8, 10)]; merge_slots([]) == []; merge_slots([(1, 4), (4, 5)]) == [(1, 5)]"""'''
EXAMPLES = [([(1, 3), (2, 6), (8, 10)], [(1, 6), (8, 10)]), ([], []), ([(1, 4), (4, 5)], [(1, 5)])]
def reference(slots):                                                          # brute force: join any two that touch until none do
    g = list(slots)
    while True:
        pair = next(((i, j) for i in range(len(g)) for j in range(i + 1, len(g)) if g[i][0] <= g[j][1] and g[j][0] <= g[i][1]), None)
        if pair is None: return sorted(g)
        a, b = g[pair[0]], g.pop(pair[1]); g[pair[0]] = (min(a[0], b[0]), max(a[1], b[1]))
def load(code):
    ns = {}
    try: exec(code, ns); return ns.get("merge_slots")
    except Exception: return None
def check(f, n=500, seed=0):
    rng = random.Random(seed); fails = []
    for _ in range(n):
        s = [(a := rng.randrange(0, 30), a + rng.randrange(0, 8)) for _ in range(rng.randrange(0, 6))]; before = list(s)
        try: out = [tuple(x) for x in f(list(s))]
        except Exception as e: out = f"{type(e).__name__}"
        if out != reference(before): fails.append(before)
    return fails
def examples_pass(f):
    try: return all([tuple(x) for x in f(list(a))] == b for a, b in EXAMPLES)
    except Exception: return False
def smallest(f, fails):                                                         # shrink: fewest slots, then smallest numbers
    return min(fails, key=lambda s: (len(s), sum(map(sum, s))))
drafts = []
for seed in range(6):
    f = load(extract(generate("Write this function. Keep the name and signature. Return only the code.\n\n" + SPEC, seed=seed)))
    ex = examples_pass(f) if f else False
    fails = check(f) if f else ["did not load"]
    drafts.append((seed, f, ex, fails))
    print(f"draft {seed + 1}: agreed examples {'pass' if ex else 'fail'}; 500 random cases: {500 - len(fails) if f else 0} right")
looked_done = [d for d in drafts if d[2]]; done = [d for d in drafts if d[2] and not d[3]]
print(f"\n{len(looked_done)} of 6 drafts passed the examples (looked done); {len(done)} of 6 were right on all 500 random cases")
d = min((x for x in drafts if x[1] and x[3]), key=lambda x: len(x[3]), default=None)   # the wrong draft that was right most often
looked_wrong = sum(1 for x in drafts if x[2] and x[3])
print(f"drafts that passed the examples but were wrong elsewhere: {looked_wrong}")
if d:
    s = smallest(d[1], d[3])
    try: said = [tuple(x) for x in d[1](list(s))]
    except Exception as e: said = type(e).__name__
    print(f"draft {d[0] + 1}, smallest failing input: {s} → it says {said}, should be {reference(s)}")
def merge_slots(slots):                                                         # the candidate’s fix: sort by start, extend with max
    out = []
    for a, b in sorted(slots):
        if out and a <= out[-1][1]: out[-1] = (out[-1][0], max(out[-1][1], b))
        else: out.append((a, b))
    return out
print(f"the fixed version: examples {'pass' if all(merge_slots(a) == b for a, b in EXAMPLES) else 'fail'}, 500 random cases: {500 - len(check(merge_slots))} right, another 500: {500 - len(check(merge_slots, seed=1))} right")
