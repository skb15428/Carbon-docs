# Purpose: solution to the exercise: turn a wish into a brief. The function says what's still missing before anybody may write code.
import re
NEED = {"problem": "whose problem, in one sentence without the word AI", "number": "a number today, measured", "goal": "the same number afterwards, with a date", "error": "what a mistake costs and who notices it", "simpler": "what was tried without AI", "test": "a test in under a week", "stop": "when we stop", "owner": "a name"}
def gaps(b):
    g = [f"{k}: {t}" for k, t in NEED.items() if not b.get(k)]
    if re.search(r"\b(AI|GPT|chatbot|LLM|agent)\b", b.get("problem", ""), re.I): g.append("problem: that's a solution, not a problem")
    for k in ("number", "goal"): g += [f"{k}: no number in it"] if b.get(k) and not re.search(r"\d", b[k]) else []
    if b.get("goal") and not re.search(r"(by|until|in) .*\d|week|month", b["goal"]): g.append("goal: by when?")
    return g
if __name__ == "__main__":
    a = dict(problem="We need an AI chatbot", goal="more satisfied customers"); print("the wish:", len(g := gaps(a)), "gaps"); [print("  ", x) for x in g]
    b = dict(problem="Customers wait 9 hours for an answer about returns", number="170 of 1,000 tickets, 41% need a second contact", goal="60% without a second contact by 30 April", error="wrong period: ₹300 goodwill; the desk notices 1 in 4", simpler="new FAQ page: 38 → 41%", test="3 days, 60 questions, Asha plays the machine", stop="under 50% after 6 weeks", owner="Meera"); print("\nthe brief:", gaps(b) or "complete"); assert not gaps(b) and len(gaps(a)) >= 8
