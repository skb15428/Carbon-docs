# Purpose: a reward function is a program that gives points, and the model will find every gap in it. We test four versions with nine tricky answers BEFORE training: does the best answer really get the most points?
import json, re
KEYS = ["name", "city", "item", "order", "kind", "wish"]; M, GOLD = "Hi, I am Imran from Chennai. My pan (order 7421) is missing a part. Please call me.", dict(name="Imran", city="Chennai", item="pan", order=7421, kind="missing", wish="call"); J = lambda **k: json.dumps({**GOLD, **k})
TRICKS = {"right": J(), "order number wrong": J(order=7412), "kind wrong": J(kind="late"), "everything “a”": json.dumps({k: "a" for k in KEYS}), "one key only": '{"order": 7421}', "whole message in every field": json.dumps({k: M for k in KEYS}), "right, plus chatter": "Of course! " + J(), "right twice": J() + J(), "empty": ""}
def load(t):
    try: d = json.loads(t); return d if isinstance(d, dict) else None
    except ValueError: return None
def v1(q, t): d = load(t); return 0. if d is None else 1.          # valid JSON
def v2(q, t): d = load(t); return 0. if d is None else sum(str(v).lower() in q.lower() for v in d.values()) / max(1, len(d))          # what's in it occurs in the text
def v3(q, t): d = load(t); w = set(re.findall(r"\w+", q.lower())); return 0. if d is None or list(d) != KEYS else .1 + .15 * sum(str(d[k]).lower() in w for k in KEYS[:4]) + .15 * (d["kind"] in ("broken", "late", "wrong", "missing")) + .15 * (d["wish"] in ("refund", "replace", "call"))          # all the keys, whole words, allowed values
def v4(q, t, gold=GOLD): d = load(t); return 0. if d is None or list(d) != KEYS else sum(d[k] == v for k, v in gold.items()) / 6          # compared with the right ticket
if __name__ == "__main__":
    F = {"1 valid JSON": v1, "2 occurs in the text": v2, "3 + keys, words, values": v3, "4 compared": v4}; print(f"{'answer':30} | " + " | ".join(F)); [print(f"{n:30} | " + " | ".join(f"{f(M, t):{len(k)}.2f}" for k, f in F.items())) for n, t in TRICKS.items()]
    print("\nas good as the right answer or better (= gaps):"); [print(f"   {k:25} {[n for n, t in TRICKS.items() if n != 'right' and f(M, t) >= f(M, TRICKS['right'])]}") for k, f in F.items()]
