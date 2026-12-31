# Purpose: exercise solution: edit distance between two product names (the fewest inserts, deletes and swaps of one letter to turn one into the other), with the edits themselves recovered from the table; checked against plain recursion on short random strings, and used to catch misspelt searches.
import functools, random
def edit(a, b):
    t = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1): t[i][0] = i
    for j in range(len(b) + 1): t[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            t[i][j] = min(t[i - 1][j] + 1, t[i][j - 1] + 1, t[i - 1][j - 1] + (a[i - 1] != b[j - 1]))   # delete, insert, keep or swap
    ops, i, j = [], len(a), len(b)
    while i or j:                                                              # walk back the way the table was filled
        if i and j and t[i][j] == t[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            if a[i - 1] != b[j - 1]: ops.append(f"swap {a[i - 1]}→{b[j - 1]}")
            i, j = i - 1, j - 1
        elif i and t[i][j] == t[i - 1][j] + 1: ops.append(f"delete {a[i - 1]}"); i -= 1
        else: ops.append(f"insert {b[j - 1]}"); j -= 1
    return t[len(a)][len(b)], ops[::-1]
def edit_brute(a, b):
    @functools.cache
    def d(i, j):
        if i == 0 or j == 0: return i + j
        return min(d(i - 1, j) + 1, d(i, j - 1) + 1, d(i - 1, j - 1) + (a[i - 1] != b[j - 1]))
    return d(len(a), len(b))
rng = random.Random(0); wrong = 0
for _ in range(500):
    a, b = "".join(rng.choice("abc") for _ in range(rng.randrange(7))), "".join(rng.choice("abc") for _ in range(rng.randrange(7)))
    n, ops = edit(a, b); wrong += n != edit_brute(a, b) or len(ops) != n
print(f"500 random pairs: different from plain recursion (or edits not matching the distance) {wrong}")
for a, b in (("sheesham", "shesham"), ("recliner", "recliner"), ("curtains", "curtian"), ("lamp", "plant")):
    n, ops = edit(a, b); print(f"  {a!r:11} → {b!r:10} distance {n}: {', '.join(ops) or 'nothing to change'}")
catalogue = ["sheesham sofa", "teak bed", "floor lamp", "curtains", "recliner", "dining table", "bookshelf"]
for q in ("shesham sofa", "flor lamp", "curtian", "bokshelf"):
    best = min(catalogue, key=lambda c: edit(q, c)[0]); print(f"  search {q!r:15} → {best!r} ({edit(q, best)[0]} edit{'s' if edit(q, best)[0] > 1 else ''})")
assert wrong == 0 and edit("sheesham", "shesham")[0] == 1 and edit("lamp", "plant")[0] == 3
print("everything right")
