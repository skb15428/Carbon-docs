# papers.py: 240 invoices from 12 suppliers with different layouts, on paper of different quality: as a PDF with text, cleanly scanned, badly scanned, photographed. Reads them with Tesseract and keeps the result on disk. Used by case study A9.
import json, os, re, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from matplotlib import font_manager as fm
DIR = os.environ.get("LAB_MODELS", "models"); f = lambda n, s: ImageFont.truetype(fm.findfont(n), s)
SUPPLIER = ["Asha Lamps", "Ravi Steel", "Meera Textiles", "Imran Paper", "Leela Foods", "Kaveri Glass", "Nila Prints", "Tara Tools", "Om Ceramics", "Priya Pack", "Deccan Wood", "Coastal Tea"]; KINDS = ["text", "scan", "bad scan", "photo"]; FIELDS = ["supplier", "number", "date", "net", "tax", "total"]
def truth(i): r = np.random.default_rng(i); net = int(r.integers(90, 9000)) * 10; tax = round(net * .18, 2); return dict(supplier=SUPPLIER[i % 12], number=f"{['INV', 'RE', 'B'][i % 3]}-{r.integers(10000, 99999)}", date=f"{r.integers(1, 29):02}.{r.integers(1, 13):02}.2026", net=f"{net:.2f}", tax=f"{tax:.2f}", total=f"{net + tax:.2f}"), KINDS[int(r.choice(4, p=[.45, .30, .15, .10]))]
def lines(t, i): L = [("Invoice", "Invoice no.", "Date", "Net", "GST 18%", "Total"), ("TAX INVOICE", "No.", "Dated", "Subtotal", "GST", "Amount due"), ("Bill", "Bill number", "Bill date", "Goods", "Tax", "To pay")][i % 3]; return [t["supplier"], L[0], f"{L[1]}: {t['number']}", f"{L[2]}: {t['date']}", f"{L[3]}: {t['net']}", f"{L[4]}: {t['tax']}", f"{L[5]}: {t['total']}"]
def picture(i):
    t, kind = truth(i); r = np.random.default_rng(1000 + i); im = Image.new("L", (760, 420), 250); d = ImageDraw.Draw(im); F = f(["DejaVu Sans", "DejaVu Serif", "DejaVu Sans Mono"][i // 3 % 3], 24); x = [40, 40, 330][i // 2 % 3]
    [d.text((40 if k < 2 else x, 22 + 52 * k), s, font=F, fill=40) for k, s in enumerate(lines(t, i))]; turn, blur, noise, dark = dict(text=(0, 0, 0, 0), scan=(.4, .5, 7, 0), **{"bad scan": (.8, 1.05, 13, 15)}, photo=(1.3, 1.25, 11, 60))[kind]
    im = im.rotate(r.normal(0, turn), fillcolor=250, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur * r.uniform(.7, 1.3))); a = np.asarray(im, float); a = a * (1 - dark / 255 * np.linspace(0, 1, a.shape[1])) + r.normal(0, noise, a.shape); return Image.fromarray(a.clip(0, 255).astype("uint8")), t, kind
def tidy(im): im = im.filter(ImageFilter.MedianFilter(3)); a, b = (np.asarray(x, float) for x in (im, im.filter(ImageFilter.GaussianBlur(25)))); return Image.fromarray((a / np.maximum(b, 1) * 235).clip(0, 255).astype("uint8"))          # specks away, light evened out: every point compared with its surroundings
def grab(words):          # words with their confidence → the fields, each with the lowest confidence of its words
    s = " ".join(w for w, _ in words); pos, at = [], 0
    for w, c in words: pos.append((at, at + len(w), c)); at += len(w) + 1
    P = dict(number=r"\b((?:INV|RE|B)[-–]\S+)", date=r"\b(\d\d[.,]\d\d[.,]\d{4})", net=r"(?:Net|Subtotal|Goods)\W+([\d.,]+)", tax=r"(?:GST 18%|GST|Tax)\W+([\d.,]+\d)(?!%)", total=r"(?:Total|Amount due|To pay)\W+([\d.,]+)"); out = {}
    for k, p in P.items(): m = re.search(p, s); out[k] = (m[1].rstrip(".,"), min(c for a, b, c in pos if a < m.end(1) and b > m.start(1))) if m else ("", 0)
    best = max(SUPPLIER, key=lambda n: sum(w in s for w in n.split())); out["supplier"] = (best, 95) if all(w in s for w in best.split()) else ("", 0); return out
def read(n=240, clean=False):          # [(truth, kind, {field: (value, confidence 0–100)}, seconds)]
    p = f"{DIR}/cache/papers-{n}{'-clean' if clean else ''}.json"
    if not os.path.exists(p):
        import pytesseract, time; R = []
        for i in range(n):
            im, t, kind = picture(i); a = time.time(); im = tidy(im) if clean and kind != "text" else im
            if kind == "text": W = [(w, 100) for w in " ".join(lines(t, i)).split()]
            else: d = pytesseract.image_to_data(im.resize((1520, 840), Image.BICUBIC), config="--psm 6", output_type=pytesseract.Output.DICT); W = [(w, int(float(c))) for w, c in zip(d["text"], d["conf"]) if w.strip()]
            R.append((t, kind, grab(W), time.time() - a))
        json.dump(R, open(p, "w"))
    return json.load(open(p))
def table(R): return {k: (len(S), np.mean([all(g[x][0] == t[x] for x in FIELDS) for t, _, g, _ in S]), np.mean([g[x][0] == t[x] for t, _, g, _ in S for x in FIELDS]), np.mean([s for *_, s in S])) for k in KINDS for S in [[r for r in R if r[1] == k]]}
if __name__ == "__main__":
    for c in (False, True): print("light evened out" if c else "as it comes", {k: f"{n} pages, all right {a:.0%}, fields {b:.0%}, {s:.2f} s" for k, (n, a, b, s) in table(read(clean=c)).items()})
