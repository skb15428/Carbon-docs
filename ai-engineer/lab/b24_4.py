# Purpose: compare two models: the classic OCR engine (Tesseract) against a small neural one (RapidOCR: one network finds text, another reads it), on the same 40 invoices, clean and spoiled, with the same rules after them.
import time
import numpy as np
from b24_1 import DOCS, FIELDS, draw, ocr_tesseract, ocr_rapid, extract_rules, same
from b24_3 import repair
from invoices import spoil

def run(ocr, kind):
    ok, whole, rest, T = [], [], [], []
    for k, (t, d) in enumerate(DOCS):
        im = repair(spoil(draw(t, d), kind, k)); t0 = time.perf_counter(); text = ocr(im); T.append(time.perf_counter() - t0); p = extract_rules(text)
        r = [same(f, p.get(f), t[f]) for f in FIELDS]; ok += r; whole.append(all(r)); rest.append(all(x for f, x in zip(FIELDS, r) if f != "items"))
    return np.mean(ok), np.mean(whole), np.median(T), np.mean(rest)
print(f"{'scan (repaired)':15} | Tesseract: fields, invoices, without items, ms | RapidOCR: fields, invoices, without items, ms")
for kind in ("clean", "tilt 8°", "faint", "noise", "low res", "blur"):
    a, b = run(ocr_tesseract, kind), run(ocr_rapid, kind)
    print(f"{kind:15} | {a[0]:6.0%} {a[1]:6.0%} {a[3]:8.0%} {a[2] * 1000:8.0f}          | {b[0]:6.0%} {b[1]:6.0%} {b[3]:8.0%} {b[2] * 1000:8.0f}")
t, d = DOCS[0]; print("\nRapidOCR, the table of invoice 1 (the lone quantity digits are missing):\n  " + "\n  ".join(ocr_rapid(draw(t, d)).splitlines()[4:7]))
