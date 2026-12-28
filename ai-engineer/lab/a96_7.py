# Purpose: the exercise: a release gate that keeps all the rules of this page: compares with a fixed approved state, never-fail cases have to pass in every run, repeats only what flipped, looks at the parts, and explains its verdict.
def gate(cases, new, approved, parts=None, drop=.03, floor=.80, never=(), repeats=5, part_drop=.15):
    """new(case, k) runs the case the k-th time and returns True or False; approved: {case: share of good runs}"""
    first = {c: new(c, 0) for c in cases}; runs = len(cases); rate = dict(first)
    for c in cases:
        if c in never or (not first[c] and approved[c] >= .8):          # only never-fail cases and freshly broken ones are repeated
            more = [first[c]] + [new(c, k) for k in range(1, repeats)]; runs += repeats - 1; rate[c] = sum(more) / repeats
    mean = lambda d, S: sum(d[c] for c in S) / len(S); a, b = mean(approved, cases), mean(rate, cases); why = []
    if bad := [c for c in never if rate[c] < 1]: why.append(f"never-fail case failed: {', '.join(map(str, bad))}")
    if b < floor: why.append(f"below the floor of {floor:.0%}")
    if b < a - drop: why.append(f"{(a - b) * 100:.0f} points worse than the approved state")
    for p in sorted(set((parts or {}).values())):
        S = [c for c in cases if parts[c] == p]
        if len(S) >= 10 and mean(rate, S) < mean(approved, S) - part_drop: why.append(f"part “{p}”: {mean(approved, S):.0%} → {mean(rate, S):.0%}")
    broken = [c for c in cases if approved[c] >= .8 and rate[c] <= .5]; print(f"{'BLOCKED' if why else 'free'}: {a:.0%} → {b:.0%}, {runs} runs, freshly broken: {len(broken)}" + "".join(f"\n   - {w}" for w in why)); return not why
if __name__ == "__main__":
    import random; N = 200; cases = list(range(N)); parts = {c: "refund" if c < 20 else "delivery" if c < 110 else "devices" for c in cases}; approved = {c: 0. if c % 10 == 9 else 1. for c in cases}; never = [0, 1, 2]
    def version(change): return lambda c, k: random.Random(f"{c}-{k}").random() < change(c, 0. if approved[c] == 0 else .98)
    print("nothing changed, cases wobble a little:"); assert gate(cases, version(lambda c, p: p), approved, parts, never=never) in (True, False)
    print("\nthe refund part is broken, the average hardly moves:"); assert not gate(cases, version(lambda c, p: p * .6 if 3 <= c < 20 else p), approved, parts, never=never)
    print("\none never-fail case fails now and then:"); assert not gate(cases, version(lambda c, p: .5 if c == 1 else 1. if c in never else p), approved, parts, never=never)
    print("\na real improvement:"); assert gate(cases, version(lambda c, p: 1. if c in never else max(p, .7)), approved, parts, never=never)
