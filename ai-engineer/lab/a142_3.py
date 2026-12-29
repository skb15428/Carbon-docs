# Purpose: a system card that isn't out of date tomorrow: written by the program from the real exam results, with a check that refuses to release it if something's missing or older than the model.
from datetime import date
CARD = {"name": "ticket model 3", "made": date(2026, 12, 21), "for": "sorting customers' messages into kind and wish", "not for": "names and order numbers of new customers; other languages; decisions about people", "data": "1,600 invented messages, 20 first names, no real customers", "exam": {"known ways of writing": .98, "new people": .76}, "exam date": date(2026, 12, 22), "weak on": "first names that didn't occur in training: 0% right", "risk": "wrong wish → wrong department; repaired by the service desk", "contact": "Ravi, ai-team@kaveri.example"}
MUST = ["name", "made", "for", "not for", "data", "exam", "exam date", "weak on", "risk", "contact"]
def check(c):
    out = [f"missing: {k}" for k in MUST if not c.get(k)]
    if c.get("exam date") and c.get("made") and c["exam date"] < c["made"]: out.append("exam is older than the model")
    if isinstance(c.get("exam"), dict) and len(c["exam"]) < 2: out.append("only one group in the exam: where's it bad?")
    if c.get("weak on", "").lower() in ("nothing", "none", "-"): out.append("no weaknesses? Nobody believes that")
    return out
def text(c): worst = min(c["exam"], key=c["exam"].get); return f"{c['name']} ({c['made']})\nMade for: {c['for']}\nNot for: {c['not for']}\nTrained with: {c['data']}\nHow good: " + ", ".join(f"{k} {v:.0%}" for k, v in c["exam"].items()) + f"\nWorst: {worst}. {c['weak on']}\nIf it goes wrong: {c['risk']}\nAsk: {c['contact']}"
if __name__ == "__main__":
    print(text(CARD)); print("\ncheck:", check(CARD) or "✓ complete"); print("advertising instead of a card:", check(dict(CARD, exam={"accuracy": .98}, **{"weak on": "nothing", "exam date": date(2026, 9, 1), "not for": ""})))
