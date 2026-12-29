# Purpose: solution to the exercise: a pipeline that decides by itself: tests, exam against the last version, canary with a limit, and back again automatically. Everything in the log.
def release(new, old, exam, canary, log, drop=.02, steps=(.05, .25, 1.)):          # exam(version) → share right; canary(version, share) → share of bad answers
    if not new["tests"]: log.append((new["n"], "tests", "stop")); return old
    a, b = exam(new), exam(old)
    if a < b - drop: log.append((new["n"], f"exam {a:.0%} against {b:.0%}", "stop")); return old
    base = canary(old, 1.)
    for s in steps:
        c = canary(new, s)
        if c > base * 1.5 + .002: log.append((new["n"], f"{s:.0%} of the users: {c:.1%} bad instead of {base:.1%}", "back")); return old
        log.append((new["n"], f"{s:.0%} of the users: {c:.1%} bad", "on"))
    return new
if __name__ == "__main__":
    V = [dict(n="v9", tests=False, exam=.95, live=.01), dict(n="v10", tests=True, exam=.84, live=.01), dict(n="v11", tests=True, exam=.93, live=.06), dict(n="v12", tests=True, exam=.93, live=.011)]; live, log = dict(n="v8", tests=True, exam=.91, live=.012), []
    for v in V: live = release(v, live, lambda x: x["exam"], lambda x, s: x["live"], log); print(f"after {v['n']}: live is {live['n']}")
    print(); [print("  ", *x) for x in log]; assert live["n"] == "v12" and [x[2] for x in log] == ["stop", "stop", "back", "on", "on", "on"]
