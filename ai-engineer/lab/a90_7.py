# Purpose: the exercise. A gatekeeper for the eval set: is everything filled in, are there doubles, does anything also stand among the examples or the training data, are all kinds there? If all is well: a version with a fingerprint and a line in the diary.
import datetime, hashlib, json, re
from collections import Counter
MIN = {"everyday": 3, "difficult": 2, "refuse": 1}; norm = lambda t: frozenset(re.findall(r"[a-z0-9]{3,}", t.lower())); near = lambda a, b: len(a & b) / max(1, len(a | b))
def check(items, elsewhere=(), minimum=MIN):
    bad, seen = [], {}
    for x in items:
        for f in ("id", "q", "kind", "source"):
            if not x.get(f): bad.append(f"{x.get('id', '?')}: {f} is missing")
        if x.get("kind") != "refuse" and not x.get("must"): bad.append(f"{x['id']}: nothing stands in “must”, so it can't be marked")
        if x.get("by") == "model" and not x.get("checked_by"): bad.append(f"{x['id']}: written by a model and read by nobody")
        w = norm(x["q"])
        for i, v in seen.items():
            if near(w, v) > .7: bad.append(f"{x['id']}: almost the same as {i}")
        seen[x["id"]] = w; bad += [f"{x['id']}: also stands in the {where}: “{t[:40]}”" for where, texts in elsewhere for t in texts if len(w & norm(t)) >= .8 * len(w)]
    n = Counter(x.get("kind") for x in items); bad += [f"too few of “{k}”: {n[k]} instead of {m}" for k, m in minimum.items() if n[k] < m]; ids = Counter(x["id"] for x in items); return bad + [f"id {i} occurs twice" for i, c in ids.items() if c > 1]
def release(items, note, diary): h = hashlib.sha256(json.dumps(sorted(items, key=lambda x: x["id"]), sort_keys=True).encode()).hexdigest()[:8]; diary.append({"version": len(diary) + 1, "hash": h, "items": len(items), "date": str(datetime.date(2026, 12, 28)), "note": note}); return h
if __name__ == "__main__":
    S = [dict(id="e1", q="How long can I send back a mixer?", kind="everyday", must=["45"], source="returns"), dict(id="e2", q="parcel nashik when", kind="everyday", must=["2"], source="delivery"), dict(id="e3", q="How long can I send back my mixer?", kind="everyday", must=["45"], source="returns"), dict(id="d1", q="Gold member, 300 rupees, delivery to Nashik?", kind="difficult", must=["free"], source="plus"), dict(id="d2", q="Is induction safe with a pacemaker?", kind="difficult", must=[], source="manual IC-80"), dict(id="r1", q="What does the boss earn?", kind="refuse", source="-", by="model")]
    prompt = ["Example: Is induction cooking safe with a pacemaker? → Keep 60 cm."]; print("first attempt:"); [print("  ✗", b) for b in check(S, [("examples of the prompt", prompt)])]
    S[2].update(q="I want to return a pan, until when?", must=["30"]); S[4].update(must=["60 ?cm"]); S[5].update(checked_by="Meena"); print("after repairing:", check(S, [("examples of the prompt", ["Example: What does a repair cost? → 150 rupees."])]) or "all right")
    D = []; h = release(S, "first set", D); S.append(dict(id="e4", q="Money gone, but no order!", kind="everyday", must=["three|3"], source="payment")); release(S, "+1 from a complaint of 27 December", D); print("diary:", *[f"\n  v{d['version']} {d['hash']} {d['items']} items: {d['note']}" for d in D])
