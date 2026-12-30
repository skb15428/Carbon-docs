# Purpose: solution to the exercise: a runner for exams that only calculates what's new, never counts a technical fault as a wrong answer, and only compares what's been asked both times.
import hashlib, json
fp = lambda *x: hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
class Fault(Exception): pass          # technical: overloaded, line cut
class Runner:
    def __init__(s): s.kept, s.calls = {}, 0
    def step(s, name, f, *x):          # the same function with the same input: from the store
        k = fp(name, x)
        if k not in s.kept: s.calls += 1; s.kept[k] = f(*x)
        return s.kept[k]
    def run(s, cases, system, judge, again=3):          # system, judge: (version, function)
        R = {}
        for c in cases:
            k = fp(c["q"], c["right"]); R[k] = None          # None: we don't know
            for _ in range(again):
                try: a = s.step("answer " + system[0], system[1], c["q"]); R[k] = bool(s.step("judge " + judge[0], judge[1], c["q"], a, c["right"])); break
                except Fault: continue
        return R
def compare(a, b):
    both = [k for k in a if k in b and a[k] is not None and b[k] is not None]; up, down = sum(b[k] > a[k] for k in both), sum(b[k] < a[k] for k in both)
    from math import comb
    n = up + down; p = min(1., 2 * sum(comb(n, i) for i in range(max(up, down), n + 1)) / 2 ** n) if n else 1.; return dict(compared=len(both), left_out=len({*a, *b}) - len(both), old=sum(a[k] for k in both) / len(both), new=sum(b[k] for k in both) / len(both), better=up, worse=down, chance=round(p, 3))
if __name__ == "__main__":
    import random
    C = [dict(q=f"{i} + {i % 7}", right=str(i + i % 7)) for i in range(120)]; r = random.Random(0)
    def v1(q): return str(eval(q) + (int(q.split()[0]) % 5 == 0))          # wrong in every fifth case
    def v2(q):
        if r.random() < .1: raise Fault("overloaded")
        return str(eval(q) + (int(q.split()[0]) % 15 == 0))
    J = ("exact", lambda q, a, right: a == right); R = Runner(); a = R.run(C, ("v1", v1), J); n = R.calls; again = R.run(C, ("v1", v1), J); assert again == a and R.calls == n, "nothing's calculated twice"
    b = R.run(C, ("v2", v2), J); print("v1 → v2:", compare(a, b)); j = R.calls; R.run(C, ("v1", v1), ("mild", lambda q, a, right: True)); assert R.calls - j == 120, "a new judge doesn't need new answers"
    dead = R.run(C[:5], ("v3", lambda q: (_ for _ in ()).throw(Fault())), J); assert set(dead.values()) == {None}, "a fault isn't a wrong answer"; x = compare(a, {**b, "other": True}); assert x["left_out"] >= 1 and x["compared"] <= 120; print("everything right")
