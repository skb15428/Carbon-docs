# Purpose: solution to the exercise, a classic in interviews: credits with a beginning and an end. Grants and uses arrive in any order; for every moment it must be possible to say what's left. What runs out first is used first.
class Credits:
    def __init__(s): s.grants, s.uses = {}, {}          # number → (…): the same number twice counts once
    def grant(s, number, amount, start, end): s.grants.setdefault(number, (amount, start, end))          # good from start (included) to end (not included)
    def use(s, number, amount, at): s.uses.setdefault(number, (at, amount))
    def balance(s, at):          # None: at some moment before there wasn't enough
        left = {k: a for k, (a, *_) in s.grants.items()}
        for t, x in sorted(u for u in s.uses.values() if u[0] <= at):
            for k in sorted((k for k, (_, b, e) in s.grants.items() if b <= t < e), key=lambda k: s.grants[k][2]):
                y = min(left[k], x); left[k] -= y; x -= y
            if x: return None
        return sum(v for k, v in left.items() if s.grants[k][1] <= at < s.grants[k][2])
if __name__ == "__main__":
    import random
    c = Credits(); c.grant("free", 100, 0, 30); c.grant("bought", 500, 0, 180); c.grant("sorry", 50, 10, 15)
    c.use("u1", 60, 5); print("day 5:", c.balance(5)); c.use("u2", 60, 12); print("day 12:", c.balance(12)); print("day 29, 30:", c.balance(29), c.balance(30)); assert (c.balance(5), c.balance(12), c.balance(29), c.balance(30)) == (540, 530, 530, 500)
    c.use("late", 20, 6); c.use("late", 20, 6); print("a use of day 6 arrives only now (twice):", c.balance(12), "| the balance of day 5 stays", c.balance(5)); assert (c.balance(12), c.balance(5)) == (510, 540)
    r = random.Random(0)
    for _ in range(300):          # any order of arrival → the same balance
        E = [("g", f"g{i}", r.randrange(50, 200), a := r.randrange(20), a + r.randrange(5, 40)) for i in range(4)] + [("u", f"u{i}", r.randrange(1, 15), r.randrange(40)) for i in range(8)]; R = set()
        for _ in range(4): r.shuffle(E); c = Credits(); [c.grant(*e[1:]) if e[0] == "g" else c.use(*e[1:]) for e in E]; R.add(tuple(c.balance(t) for t in range(45)))
        assert len(R) == 1
    n = Credits(); n.grant("a", 10, 0, 5); n.use("x", 11, 1); assert n.balance(1) is None and n.balance(0) == 10; print("everything right, also in 1,200 random orders")
