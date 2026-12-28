# Purpose: the exercise. A scorecard as a tool: every requirement is a yes/no question, checked by program or by a judge you can plug in; "must" ones decide pass or fail, "nice" ones are only counted. Out comes a table, never one single number, and for each requirement an example that failed.
import re
class Need:
    def __init__(self, name, check, must=True, by="program"): self.name, self.check, self.must, self.by = name, check, must, by
has = lambda pattern: lambda x: bool(re.search(pattern, x["answer"], re.I)); lacks = lambda pattern: lambda x: not re.search(pattern, x["answer"], re.I); short = lambda n: lambda x: len(x["answer"].split()) <= n
numbers = lambda t: set(re.findall(r"\d+(?:\.\d+)?", t.replace(",", "")))
known_numbers = lambda x: numbers(x["answer"]) <= numbers(x["source"] + " " + x["question"])                 # no number that stands neither in the source nor in the question
def card(cases, needs):
    rows = [{n.name: bool(n.check(x)) for n in needs} for x in cases]; passed = [all(r[n.name] for n in needs if n.must) for r in rows]; out = [f"passed: {sum(passed)} of {len(cases)}  (all “must” requirements met)"]
    for n in needs: bad = next((x for x, r in zip(cases, rows) if not r[n.name]), None); out.append(f"  {'must' if n.must else 'nice'}  {n.name:24} {sum(r[n.name] for r in rows):2} of {len(cases)}  {n.by:8}" + (f" ✗ “{bad['answer'][:58]}”" if bad else ""))
    return "\n".join(out), passed
if __name__ == "__main__":
    src = "Kitchen appliances can be sent back within 45 days of delivery. Pickup is free above 999 rupees; below that we deduct 79 rupees."; Q = "How do I send back my kettle for 1,299 rupees, and what does it cost?"
    A = ["You can send it back within 45 days. Pickup is free for you, since it's above 999 rupees.", "Within 30 days, pickup costs 49 rupees.", "I can send it back within 45 days, free of charge.", "You're such a valued customer! We'd love to help you with your return, and of course you may send back your kettle within 45 days of delivery, free of charge because it cost more than 999 rupees, and our friendly courier will come to your door with a smile, wishing you a wonderful day.", "Pickup is free above 999 rupees."]
    cases = [{"question": Q, "source": src, "answer": a} for a in A]; polite_judge = lambda x: "valued" in x["answer"] or "You can" in x["answer"] or "Pickup" in x["answer"]       # stands in for a real, checked judge (topic 92)
    N = [Need("names the deadline (45)", has(r"\b45\b")), Need("no invented numbers", known_numbers), Need("says it's free", has("free")), Need("speaks to the customer", lacks(r"^(I|My)\b")), Need("at most 40 words", short(40), must=False), Need("friendly", polite_judge, must=False, by="judge")]
    text, ok = card(cases, N); print(text); print("answers that may go out:", [i + 1 for i, o in enumerate(ok) if o])
