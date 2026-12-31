# Purpose: exercise solution: let the numbers check themselves. An invoice is accepted without a person only if its GST number’s check character fits and the amounts add up; everything else goes to review. How many need a person, and how many mistakes slip through?
import random
import numpy as np
from b24_1 import DOCS, FIELDS, draw, ocr_tesseract, extract_rules, same
from b24_3 import repair
from invoices import spoil, KINDS, gstin_check

def checks(p):
    g, items = p.get("gstin") or "", p.get("items") or []
    try: sub, gst, tot = float(p["subtotal"]), float(p["gst"]), float(p["total"])
    except (TypeError, ValueError, KeyError): return ["amounts missing"]
    bad = []
    if len(g) != 15 or not g[:14].isalnum() or gstin_check(g[:14]) != g[14]: bad.append("GST number check")
    if abs(sum(i["qty"] * i["price"] for i in items) - sub) > .01: bad.append("items ≠ subtotal")
    if abs(round(sub * .18, 2) - gst) > .01 or abs(sub + gst - tot) > .01: bad.append("tax or total")
    if not (p.get("invoice") and p.get("date") and p.get("customer")): bad.append("field missing")
    return bad
r = random.Random(0); rows = []
for k, (t, d) in enumerate(DOCS):
    kind = r.choice(KINDS); p = extract_rules(ocr_tesseract(repair(spoil(draw(t, d), kind, k))))
    rows.append((kind, all(same(f, p.get(f), t[f]) for f in FIELDS), checks(p), [f for f in FIELDS if not same(f, p.get(f), t[f])]))
right = np.array([x[1] for x in rows]); passed = np.array([not x[2] for x in rows])
print(f"40 invoices, each spoiled in one random way, repaired, read: {right.mean():.0%} fully right")
print(f"accept everything:        {0:3} to review, wrong ones let through: {(~right).sum()}")
print(f"accept only if checks pass: {(~passed).sum():3} to review ({(~passed).mean():.0%}), wrong ones let through: {(passed & ~right).sum()}")
print(f"of those sent to review, {(~passed & ~right).sum()} really were wrong; {(~passed & right).sum()} were right but failed a check")
print("checks that failed:", ", ".join(f"{c} ×{n}" for c, n in __import__("collections").Counter(c for _, _, cs, _ in rows for c in cs).most_common()))
print("wrong but passed every check:", [f"{kind}: {', '.join(w)}" for kind, ok, cs, w in rows if not ok and not cs], "← no sum can check a name or a date")
assert (passed & ~right).sum() < (~right).sum() / 4, "the checks should stop most wrong invoices"
print("everything right")
