# Purpose: a photo to JSON: an invoice picture is read by OCR, then turned into fields twice: by plain rules and by the small model with a JSON schema. Both are checked field by field against the right answers of 40 invoices.
import json, re, subprocess, tempfile, time
import numpy as np
from invoices import make, draw, gstin_check, MONTHS
from lab import chat

def ocr_tesseract(im):
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        im.save(f.name); return subprocess.run(["tesseract", f.name, "stdout", "--psm", "6"], capture_output=True, text=True).stdout
_rapid = None
def ocr_rapid(im):                                                       # a second engine: two small neural networks (find the text, then read it)
    global _rapid
    if _rapid is None:
        from rapidocr_onnxruntime import RapidOCR; _rapid = RapidOCR()
    res, _ = _rapid(np.asarray(im.convert("RGB"))); rows = {}
    for box, text, _ in res or []:                                       # put the pieces back into lines, top to bottom
        y = (box[0][1] + box[2][1]) / 2; key = next((k for k in rows if abs(k - y) < 14), y); rows.setdefault(key, []).append((box[0][0], text))
    return "\n".join(" ".join(t for _, t in sorted(v)) for _, v in sorted(rows.items()))

num = lambda s: float(s.replace(",", "")) if s else None
def iso(d):
    if m := re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", d): return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}"
    if m := re.match(r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})", d): return f"{m[3]}-{MONTHS.index(m[2].title()) + 1:02d}-{int(m[1]):02d}" if m[2].title() in MONTHS else None
    if m := re.match(r"(\d{4})-(\d{2})-(\d{2})", d): return d[:10]
    return None
def extract_rules(text):
    g = lambda p: (m[1].strip() if (m := re.search(p, text)) else None)
    items = [{"name": m[1].strip(), "qty": int(m[2]), "price": num(m[3])} for m in re.finditer(r"^([A-Za-z][A-Za-z -]*?[A-Z]{1,2}-?\d+)\s+(\d)\s+([\d,]+\.\d\d)\s+[\d,]+\.\d\d\s*$", text, re.M)]
    return {"invoice": g(r"(KH-2026-\d{5})"), "date": iso(g(r"Date:?\s*([\w/ -]+\d{4}(?:-\d\d-\d\d)?)") or ""), "customer": g(r"Bill to:?\s*([A-Za-z ]+)"),
            "gstin": g(r"GSTIN:?\s*([0-9A-Z]{15})"), "items": items, "subtotal": num(g(r"Subtotal\s*([\d,]+\.\d\d)")), "gst": num(g(r"GST 18%\s*([\d,]+\.\d\d)")), "total": num(g(r"Total \(INR\)\s*([\d,]+\.\d\d)"))}
SCHEMA = {"type": "object", "properties": {"invoice": {"type": "string"}, "date": {"type": "string"}, "customer": {"type": "string"}, "gstin": {"type": "string"},
          "items": {"type": "array", "items": {"type": "object", "properties": {"name": {"type": "string"}, "qty": {"type": "integer"}, "price": {"type": "number"}}, "required": ["name", "qty", "price"]}},
          "subtotal": {"type": "number"}, "gst": {"type": "number"}, "total": {"type": "number"}}, "required": ["invoice", "date", "customer", "gstin", "items", "subtotal", "gst", "total"]}
BRIEF = "Copy the fields of this invoice into JSON. Dates as YYYY-MM-DD. Numbers without commas."
DESCRIBED = BRIEF + (" invoice: the invoice number, like KH-2026-12345. date: the date after 'Date:'. customer: the name after 'Bill to:'. gstin: the 15 characters after 'GSTIN:'."
                     " items: only the product lines of the table, not Subtotal, GST or Total. subtotal, gst, total: the three amounts at the bottom.")
def extract_llm(text, system=DESCRIBED):
    t = chat([{"role": "system", "content": system}, {"role": "user", "content": text}],
             max_tokens=400, response_format={"type": "json_object", "schema": SCHEMA})
    try: return json.loads(t)
    except ValueError: return {}

FIELDS = ["invoice", "date", "customer", "gstin", "items", "subtotal", "gst", "total"]
def same(f, a, b):
    if a is None or b is None: return False
    if f in ("subtotal", "gst", "total"):
        try: return abs(float(a) - float(b)) < .01
        except (TypeError, ValueError): return False
    if f == "items": return len(a) == len(b) and all(str(x.get("name", "")).strip() == y["name"] and x.get("qty") == y["qty"] and abs(float(x.get("price") or 0) - y["price"]) < .01 for x, y in zip(a, b))
    return str(a).strip() == str(b)
DOCS = [make(k) for k in range(40)]

if __name__ == "__main__":
    truth, date = DOCS[0]; im = draw(truth, date); text = ocr_tesseract(im)
    print("OCR of invoice 1 (first lines):\n  " + "\n  ".join(text.strip().splitlines()[:6]))
    print("\nrules →", json.dumps({k: extract_rules(text)[k] for k in ("invoice", "date", "total")}), "…")
    print(f"\n{'field':9} | rules | small model, field names only | small model, fields described")
    M = {"rules": extract_rules, "brief": lambda t: extract_llm(t, BRIEF), "model": extract_llm}
    acc = {n: {f: 0 for f in FIELDS} for n in M}; whole = {n: 0 for n in M}; T = {"ocr": [], **{n: [] for n in M}}
    for truth, date in DOCS:
        t0 = time.perf_counter(); text = ocr_tesseract(draw(truth, date)); T["ocr"].append(time.perf_counter() - t0)
        for name, fn in M.items():
            t0 = time.perf_counter(); p = fn(text); T[name].append(time.perf_counter() - t0); ok = [same(f, p.get(f), truth[f]) for f in FIELDS]
            for f, o in zip(FIELDS, ok): acc[name][f] += o
            whole[name] += all(ok)
    for f in FIELDS: print(f"{f:9} | {acc['rules'][f] / 40:5.0%} | {acc['brief'][f] / 40:17.0%}             | {acc['model'][f] / 40:17.0%}")
    print(f"{'all 8':9} | {whole['rules'] / 40:5.0%} | {whole['brief'] / 40:17.0%}             | {whole['model'] / 40:17.0%}   ← whole invoices with every field right")
    print(f"\ntime per invoice: OCR {np.median(T['ocr']) * 1000:.0f} ms, rules {np.median(T['rules']) * 1000:.1f} ms, small model {np.median(T['model']) * 1000:.0f} ms (answers from disk after the first run)")
