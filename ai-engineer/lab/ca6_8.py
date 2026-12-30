# Purpose: solution to the exercise: the watchman beside the agent: counts rounds and ₹, notices when it's going round in circles, and stops with a report instead of going on for ever. The same mistake three times is a sign, not bad luck.
class Watch:
    def __init__(s, rounds=60, rupees=150, same=3): s.max, s.money, s.same, s.n, s.spent, s.errors, s.best = rounds, rupees, same, 0, 0., [], None
    def step(s, cost, red, error=""):          # after every round: price, number of red tests, last line of the error
        s.n += 1; s.spent += cost; s.errors.append(error if red else ""); s.best = red if s.best is None else min(s.best, red); last = s.errors[-s.same:]
        if not red: return "done"
        if len(last) == s.same and len(set(last)) == 1: return f"stop: {s.same} × the same error"
        if s.n >= s.max: return "stop: too many rounds"
        if s.spent >= s.money: return "stop: budget used up"
        if s.n >= 12 and s.n % 12 == 0 and len({*s.errors[-12:]}) <= 3: return "stop: going round in circles"
        return "go on"
    def report(s, why): return f"{why}. {s.n} rounds, ₹{s.spent:.0f}, at best {s.best} tests red, last error: {s.errors[-1] or '–'}"
def run(w, story):
    for c, r, e in story:
        a = w.step(c, r, e)
        if a != "go on": return w.report(a)
    return w.report("stop: story over")
if __name__ == "__main__":
    print(run(Watch(), [(2, 3, "KeyError: city"), (2, 1, "assert 118 == 120"), (2, 0, "")])); print(run(Watch(), [(2, 3, "ImportError: tax")] * 9)); print(run(Watch(), [(2, 2, "AB"[i % 2]) for i in range(40)])); print(run(Watch(rupees=20), [(6, 5 - i % 3, str(i)) for i in range(9)]))
    assert "done" in run(Watch(), [(1, 0, "")]) and "3 × the same" in run(Watch(), [(1, 1, "x")] * 5) and "budget" in run(Watch(rupees=5), [(3, 1, "a"), (3, 1, "b")])
