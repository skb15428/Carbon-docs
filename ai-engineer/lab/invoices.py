# invoices.py: invented Kaveri Home invoices drawn as pictures, with the right answer for every field, and ways to spoil a scan (blur, tilt, faint ink, heavy JPEG, noise, low resolution). Used by build B24.
import io, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ITEMS = [("Mixer MX-210", 3499), ("Kettle KT-17", 1299), ("Air fryer AF-30", 5999), ("Water purifier WP-9", 13900), ("Induction IC-80", 2999),
         ("Rice cooker RC-18", 2199), ("Mixer MX-410", 6499), ("Toaster TS-2", 1599), ("Filter set P-9001", 1250)]
NAMES = ["Asha Kale", "Ravi Menon", "Sana Shah", "Kabir Rao", "Meena Iyer", "Divya Nair", "Lata Joshi", "Imran Khan", "Priya Das", "Leela Pillai"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
ALNUM = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
def gstin_check(first14):                                              # the 15th character of an Indian GST number is a check character
    s = 0
    for i, c in enumerate(first14):
        p = ALNUM.index(c) * (1 if i % 2 == 0 else 2); s += p // 36 + p % 36
    return ALNUM[(36 - s % 36) % 36]
def inr(x):                                                            # Indian grouping: 1,23,456.00
    a, b = f"{x:.2f}".split("."); head, tail = a[:-3], a[-3:]; groups = []
    while len(head) > 2: groups.insert(0, head[-2:]); head = head[:-2]
    return ",".join(([head] if head else []) + groups + [tail]) + "." + b
def make(k):
    r = random.Random(k); lines = [(n, r.randint(1, 3), p) for n, p in r.sample(ITEMS, r.randint(1, 4))]
    sub = sum(q * p for _, q, p in lines); gst = round(sub * .18, 2); total = round(sub + gst, 2)
    d = (r.randint(1, 28), r.randint(1, 12), 2026)
    date = r.choice([f"{d[0]:02d}/{d[1]:02d}/{d[2]}", f"{d[0]} {MONTHS[d[1] - 1]} {d[2]}", f"{d[2]}-{d[1]:02d}-{d[0]:02d}"])
    g14 = f"{r.choice(['27', '29', '33', '07'])}{''.join(r.choice(ALNUM[10:]) for _ in range(5))}{r.randint(1000, 9999)}{r.choice(ALNUM[10:])}1Z"
    truth = {"invoice": f"KH-2026-{r.randint(10000, 99999)}", "date": f"{d[2]}-{d[1]:02d}-{d[0]:02d}", "customer": r.choice(NAMES), "gstin": g14 + gstin_check(g14),
             "items": [{"name": n, "qty": q, "price": p} for n, q, p in lines], "subtotal": float(sub), "gst": gst, "total": total}
    return truth, date
def draw(truth, date):
    W, H = 1240, 1100; im = Image.new("L", (W, H), 255); g = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 26); b = ImageFont.truetype(BOLD, 34); s = ImageFont.truetype(FONT, 22)
    g.text((60, 50), "KAVERI HOME", font=b, fill=0); g.text((60, 95), "Kitchen appliances · Pune · support@kaveri.example", font=s, fill=60)
    g.text((60, 130), f"GSTIN: {truth['gstin']}", font=s, fill=40)
    g.text((800, 50), "TAX INVOICE", font=b, fill=0); g.text((800, 100), f"Invoice no: {truth['invoice']}", font=f, fill=0); g.text((800, 135), f"Date: {date}", font=f, fill=0)
    g.text((60, 200), f"Bill to: {truth['customer']}", font=f, fill=0)
    y = 270; g.line((60, y, W - 60, y), fill=0, width=2); g.text((70, y + 10), "Item", font=f, fill=0); g.text((700, y + 10), "Qty", font=f, fill=0); g.text((820, y + 10), "Price", font=f, fill=0); g.text((1010, y + 10), "Amount", font=f, fill=0)
    y += 50; g.line((60, y, W - 60, y), fill=0, width=1)
    for it in truth["items"]:
        y += 15; g.text((70, y), it["name"], font=f, fill=0); g.text((710, y), str(it["qty"]), font=f, fill=0); g.text((820, y), inr(it["price"]), font=f, fill=0); g.text((1010, y), inr(it["qty"] * it["price"]), font=f, fill=0); y += 35
    y += 20; g.line((60, y, W - 60, y), fill=0, width=1)
    for label, v in (("Subtotal", truth["subtotal"]), ("GST 18%", truth["gst"]), ("Total (INR)", truth["total"])):
        y += 20; g.text((760, y), label, font=b if label.startswith("Total") else f, fill=0); g.text((1010, y), inr(v), font=b if label.startswith("Total") else f, fill=0); y += 30
    g.text((60, H - 80), "Thank you for shopping with Kaveri Home. Returns within 30 days, appliances 45 days.", font=s, fill=80)
    return im
def spoil(im, kind, seed=0):
    r = np.random.default_rng(seed)
    if kind == "clean": return im
    if kind == "blur": return im.filter(ImageFilter.GaussianBlur(2.2))
    if kind == "tilt 3°": return im.rotate(3, expand=True, fillcolor=255)
    if kind == "tilt 8°": return im.rotate(8, expand=True, fillcolor=255)
    if kind == "faint": return ImageEnhance.Contrast(im).enhance(.25)
    if kind == "jpeg 8": buf = io.BytesIO(); im.save(buf, "JPEG", quality=8); return Image.open(io.BytesIO(buf.getvalue())).convert("L")
    if kind == "noise": a = np.asarray(im, np.float32) + r.normal(0, 60, (im.height, im.width)); return Image.fromarray(a.clip(0, 255).astype(np.uint8))
    if kind == "low res": return im.resize((im.width // 3, im.height // 3)).resize(im.size)
    raise ValueError(kind)
KINDS = ["clean", "blur", "tilt 3°", "tilt 8°", "faint", "jpeg 8", "noise", "low res"]
