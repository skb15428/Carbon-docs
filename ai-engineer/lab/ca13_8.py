# Purpose: solution to the exercise: the list of tasks over several meetings. The same task isn't entered twice, “that's done” closes it, whoever takes it over becomes the owner, and before each meeting there's a list of what's overdue.
import re
from datetime import date
key = lambda t: frozenset(w for w in re.findall(r"\w+", t.lower()) if w not in {"the", "a", "to", "of", "for", "in", "by", "about", "new"})
class Tasks:
    def __init__(s): s.L = []
    def find(s, t): k = key(t); return next((x for x in s.L if x["open"] and len(k & key(x["task"])) / len(k | key(x["task"])) >= .6), None)
    def add(s, owner, task, due, proof):
        if not owner: return "question: who does it?"
        x = s.find(task)
        if x: old = x["owner"]; x.update(owner=owner, due=due or x["due"]); x["proof"].append(proof); return "known" if old == owner else f"goes from {old} to {owner}"
        s.L.append(dict(owner=owner, task=task, due=due, open=True, proof=[proof])); return "new"
    def done(s, task): x = s.find(task); x and x.update(open=False); return "closed" if x else "unknown"
    def overdue(s, today): return [(x["owner"], x["task"], (today - x["due"]).days) for x in s.L if x["open"] and x["due"] and x["due"] < today]
if __name__ == "__main__":
    t = Tasks(); print(t.add("Ravi", "send the contract to the supplier", date(2026, 12, 4), "M1, 12:30"), "|", t.add("Ravi", "send contract to the new supplier", None, "M2, 3:10"), "|", t.add("Meera", "send the contract to the supplier", date(2026, 12, 18), "M2, 3:40"), "|", t.add(None, "clean up the archive", None, "M2, 20:00")); print(t.add("Imran", "test the payment", date(2026, 12, 10), "M2, 8:00"), "|", t.done("test the payment"), "|", t.done("water the plants")); print("overdue on 22 December:", t.overdue(date(2026, 12, 22)), "| proofs:", t.L[0]["proof"])
    assert len(t.L) == 2 and t.L[0]["owner"] == "Meera" and t.overdue(date(2026, 12, 22)) == [("Meera", "send the contract to the supplier", 4)]
