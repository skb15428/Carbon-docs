# Purpose: exercise solution: a property test for parse(), with no library: 2,000 random valid tickets written the many ways a model might write them (other key order, spaces, text around) must come back equal, and 2,000 random breakages (a bad intent, urgency out of range, a malformed order number, an extra field, a missing field, cut-off JSON) must all be refused.
import json, random
from pydantic import ValidationError
from b30_1 import Ticket, parse
rng = random.Random(0)
INTENTS = ["where_is_order", "return", "complaint", "other"]
def random_ticket():
    return Ticket(intent=rng.choice(INTENTS), order_id=rng.choice([None, f"KH-{rng.randrange(2020, 2030)}-{rng.randrange(10**5):05}"]),
                  urgency=rng.randrange(1, 6), summary=" ".join(rng.choice(["sofa", "late", "torn", "refund", "“quote”", "₹1,200", "back\\slash"]) for _ in range(rng.randrange(1, 8))))
def as_a_model_might_write_it(t):
    d = t.model_dump(); keys = list(d); rng.shuffle(keys)
    body = json.dumps({k: d[k] for k in keys}, ensure_ascii=rng.random() < .5, indent=rng.choice([None, 1, 2]))
    return rng.choice(["", "Sure!\n", "Here is the JSON: "]) + body + rng.choice(["", "\n", " Hope this helps."])
BREAK = {
    "bad intent": lambda d: {**d, "intent": "refund"}, "urgency 0": lambda d: {**d, "urgency": 0}, "urgency 6": lambda d: {**d, "urgency": 6},
    "order id format": lambda d: {**d, "order_id": "KH-123"}, "extra field": lambda d: {**d, "mood": "calm"},
    "missing summary": lambda d: {k: v for k, v in d.items() if k != "summary"}, "summary too long": lambda d: {**d, "summary": "x" * 121}}
same = sum(parse(as_a_model_might_write_it(t)) == t for t in (random_ticket() for _ in range(2_000)))
print(f"2,000 random valid tickets, written in random ways: {same:,} came back equal")
let_through = {}
for _ in range(2_000):
    name = rng.choice(list(BREAK) + ["cut off"]); d = random_ticket().model_dump()
    text = json.dumps(d)[:-rng.randrange(1, 10)] if name == "cut off" else json.dumps(BREAK[name](d))
    try: parse(text); let_through[name] = let_through.get(name, 0) + 1
    except (ValueError, ValidationError): pass
print(f"2,000 random breakages of 8 kinds: let through {sum(let_through.values())}" + (f" {let_through}" if let_through else ""))
assert same == 2_000 and not let_through
print("everything right")
