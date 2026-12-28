# Purpose: what does a picture cost, and what does it need? First tokens and rupees by the published rules (December 2026). Then: how much smaller may a page be made before the text can't be read any more? Measured with text recognition on a drawn invoice.
import math, cv2, numpy as np
def claude(w, h, edge=2576, most=4784):          # one token per 28 × 28 pixels; larger pictures are shrunk first (standard models: edge 1568, 1568 tokens)
    f = min(1, edge / max(w, h)); n = lambda f: math.ceil(w * f / 28) * math.ceil(h * f / 28)
    while n(f) > most: f *= .995
    return n(f), f
def openai(w, h, most=2500, times=1.2): f = min(1, 2048 / max(w, h)); f = min(f, math.sqrt(most * 1024 / (w * h * f * f)) * f) if w * h * f * f / 1024 > most else f; return round(math.ceil(w * f / 32) * math.ceil(h * f / 32) * times), f          # detail “high”
def page(size=11, dpi=150):          # an invoice on A4; size: height of the letters in points (11 = normal letter, 6 = small print)
    w, h = int(8.27 * dpi), int(11.7 * dpi); img = np.full((h, w), 255, np.uint8); px = size / 72 * dpi; r = np.random.default_rng(3); T = []
    for k in range(24): t = f"Item {r.integers(1000, 9999)}  Qty {r.integers(1, 40)}  Rs {r.integers(100, 99999)}.{r.integers(10, 99)}"; T.append(t); cv2.putText(img, t, (int(.6 * dpi), int((1.2 + k * .38) * dpi)), cv2.FONT_HERSHEY_SIMPLEX, px / 30, 0, max(1, round(px / 14)), cv2.LINE_AA)
    return img, T
def read(img): import pytesseract; return pytesseract.image_to_string(img, config="--psm 6")
def numbers_right(img, T): got = read(img); want = [n for t in T for n in t.replace("Item", "").replace("Qty", "").replace("Rs", "").split()]; have = got.replace(",", "").split(); return sum(n in have for n in want) / len(want)
if __name__ == "__main__":
    print(f"{'':34} pixels      | Claude        | OpenAI, high  | ₹ at ₹80 per million (Claude / OpenAI)")
    for n, w, h in (("icon", 200, 200), ("square", 1024, 1024), ("screen", 1920, 1080), ("A4 at 150 dpi", 1240, 1754), ("A4 at 300 dpi", 2480, 3508), ("phone photo, 12 megapixels", 4032, 3024)): (a, fa), (b, fb) = claude(w, h), openai(w, h); print(f"{n:34} {w:4} × {h:4} | {a:5,} ({fa:4.0%}) | {b:5,} ({fb:4.0%}) | ₹{a * 80 / 1e6:.2f} / ₹{b * 80 / 1e6:.2f}")
    print("(in brackets: shrunk to)\n\nnumbers read correctly on an invoice, by resolution (72 numbers)\ndots per inch | pixels        | tokens (28 × 28) | letters 11 points: height, right | small print 6 points")
    for dpi in (300, 200, 150, 100, 75, 50):
        row = []
        for size in (11, 6): img, T = page(size, 300); s = cv2.resize(img, None, fx=dpi / 300, fy=dpi / 300, interpolation=cv2.INTER_AREA); row.append((size / 72 * dpi * .7, numbers_right(s, T)))
        w, h = int(8.27 * dpi), int(11.7 * dpi); print(f"{dpi:13} | {w:5} × {h:5} | {math.ceil(w / 28) * math.ceil(h / 28):16,} | {row[0][0]:11.0f} px, {row[0][1]:14.0%} | {row[1][0]:4.0f} px, {row[1][1]:.0%}")
