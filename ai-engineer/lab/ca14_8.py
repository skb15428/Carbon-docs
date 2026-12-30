# Purpose: solution to the exercise: a rule as a table with a version. It says what happens, why, and which edition decided; and before a new edition goes live it shows what would change on old posts.
STEPS = ["stays", "label", "fewer see it", "person", "removed"]
class Policy:
    def __init__(s, version, lines): s.version, s.lines = version, lines          # lines: (name, condition on the answers, step); the strictest one counts
    def decide(s, answers): hit = [(STEPS.index(step), name, step) for name, cond, step in s.lines if cond(answers)]; i, name, step = max(hit, default=(0, "nothing against it", "stays")); return dict(step=step, reason=name, version=s.version)
def difference(old, new, P): return [(t, old.decide(a)["step"], new.decide(a)["step"]) for t, a in P if old.decide(a)["step"] != new.decide(a)["step"]]
V1 = Policy("2026-12-28", [("no selling", lambda a: a.get("sells"), "removed"), ("insult", lambda a: a.get("insult", 0) > .8, "removed"), ("perhaps an insult", lambda a: .4 < a.get("insult", 0) <= .8, "person")])
V2 = Policy("2026-12-31", [("payment in advance", lambda a: a.get("sells") and a.get("advance"), "removed"), ("insult", lambda a: a.get("insult", 0) > .8, "removed"), ("perhaps an insult", lambda a: .4 < a.get("insult", 0) <= .8, "fewer see it")])
if __name__ == "__main__":
    P = [("old mixer, 800 rupees", dict(sells=True)), ("transfer first, then I send it", dict(sells=True, advance=True)), ("you ninny", dict(insult=.6)), ("great dal!", {}), ("get lost, loser", dict(insult=.93))]; [print(f"{t:32} → {V1.decide(a)}") for t, a in P]; print("\nwith the new edition these change:"); [print(f"   {t:32} {a} → {b}") for t, a, b in difference(V1, V2, P)]
    assert V2.decide(dict(sells=True))["step"] == "stays" and V2.decide(dict(sells=True, advance=True, insult=.5))["step"] == "removed" and len(difference(V1, V2, P)) == 2
