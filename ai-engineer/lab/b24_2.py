# Purpose: measure accuracy and delay properly: fields against whole documents, which characters the OCR confuses, how sure 40 invoices let you be, and what one invoice costs in time and money.
import collections, math, time
import numpy as np
from b24_1 import DOCS, FIELDS, draw, ocr_tesseract, extract_rules, same

R, T = [], []
for truth, date in DOCS:
    t0 = time.perf_counter(); text = ocr_tesseract(draw(truth, date)); p = extract_rules(text); T.append(time.perf_counter() - t0); R.append((truth, p))
field = {f: np.mean([same(f, p.get(f), t[f]) for t, p in R]) for f in FIELDS}; doc = np.mean([all(same(f, p.get(f), t[f]) for f in FIELDS) for t, p in R])
print(f"fields right on average: {np.mean(list(field.values())):.1%}; whole invoices right: {doc:.0%}")
print(f"  each field is checked once per invoice, so 8 fields at {np.mean(list(field.values())):.1%} still leave {1 - doc:.0%} of invoices with a mistake somewhere")
conf = collections.Counter()
for t, p in R:
    a, b = t["gstin"], p.get("gstin") or ""
    if a != b and len(a) == len(b): conf.update(f"{x}→{y}" for x, y in zip(a, b) if x != y)
print("GST numbers misread:", sum(t["gstin"] != (p.get("gstin") or "") for t, p in R), "of 40; characters confused:", ", ".join(f"{k} ×{v}" for k, v in conf.most_common(5)))
def wilson(k, n, z=1.96):
    q = k / n; c = (q + z * z / (2 * n)) / (1 + z * z / n); h = z * math.sqrt(q * (1 - q) / n + z * z / (4 * n * n)) / (1 + z * z / n); return c - h, c + h
lo, hi = wilson(round(doc * 40), 40); print(f"whole invoices right: {doc:.0%}, but with 40 invoices the truth could be anywhere from {lo:.0%} to {hi:.0%}")
s = np.median(T); print(f"\ntime: {s * 1000:.0f} ms an invoice (OCR almost all of it) → {3600 / s:,.0f} an hour on one core")
print(f"cost on a ₹7.5-an-hour machine with 2 cores: ₹{7.5 / (2 * 3600 / s) * 1000:.2f} per 1,000 invoices; the small model would add {11.3:.1f} s each")
