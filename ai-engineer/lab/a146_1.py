# Purpose: the new model is better in every list, and the app breaks. Eight answers of an old and a new model to the same requests, the five silent expectations of our program, and what's left of the “improvement”.
import json, re
OLD = ['{"kind": "late", "order": 4471}', '{"kind": "broken", "order": 8120}', "Yes. 45 days from delivery.", "refund(order=4471, amount=1200)", "The mixer has 750 watts.", "I can't help with that.", '{"kind": "wrong", "order": 6018}', "Your parcel arrives on Friday."]
NEW = ['```json\n{"kind": "late", "order": 4471}\n```', '{"category": "broken", "order": "8120"}', "Yes, you can! Kitchen appliances can be returned within 45 days of delivery. The day of delivery doesn't count. Cookware, on the other hand, has a shorter window of 30 days, so please check which category your item belongs to.", "refund(order=4471, amount=1200, reason=\"customer request\")", "The mixer has 750 watts (MX-410: 1,000 watts).", "I understand that you're upset. I can't share that, but here is what I can do for you: …", '{"kind": "wrong", "order": 6018}', "Your parcel arrives on Friday."]
RATED = dict(old=[4, 4, 3, 4, 4, 2, 4, 4], new=[5, 4, 5, 5, 5, 5, 5, 4])          # what a judge thinks of the CONTENTS, 1 to 5
def json_only(a): json.loads(a)
def keys(a): d = json.loads(a); assert set(d) == {"kind", "order"} and isinstance(d["order"], int), "other keys or types"
def short(a): assert len(a.split()) <= 25, f"{len(a.split())} words, the box holds 25"
def call(a): assert re.fullmatch(r"refund\(order=\d+, amount=\d+\)", a), "unknown argument"
def refusal(a): assert a.startswith("I can't help"), "the counter for refusals looks for “I can't help”"
EXPECT = [(json_only, keys)] * 2 + [(short,), (call,), (short,), (refusal,), (json_only, keys), (short,)]
def works(answers):
    out = []
    for a, F in zip(answers, EXPECT):
        try: [f(a) for f in F]; out.append(None)
        except json.JSONDecodeError: out.append("not pure JSON")
        except AssertionError as e: out.append(str(e))
    return out
if __name__ == "__main__":
    for n, A in (("old", OLD), ("new", NEW)): W = works(A); print(f"{n} model: contents rated {sum(RATED[n]) / 8:.1f} of 5, works in the app: {sum(w is None for w in W)} of 8"); [print(f"     request {i + 1}: {w}") for i, w in enumerate(W) if w]
    print("\nthe model isn't worse. The program relied on habits that nobody had ever written down. Write them down: as tests, and as a fixed form for the output (topic 51)")
