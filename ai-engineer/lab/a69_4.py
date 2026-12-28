# Purpose: showing the proof as a picture. From the quoted sentence to the frame on the page, so that the answer can highlight it; and what storing pages as pictures and vectors costs.
import io, re, pdfplumber, pypdfium2
from PIL import ImageDraw
def frame(pdf, quote):                                                        # looks for the words of the quote one after another among the words of the page, and returns page number and box
    want = [w for w in re.split(r"\W+", quote.lower()) if w]
    for k, page in enumerate(pdf.pages):
        W = [(p, w) for w in page.extract_words() for p in re.split(r"\W+", w["text"].lower()) if p]; words = [p for p, _ in W]
        for i in range(len(words) - len(want) + 1):
            if words[i:i + len(want)] == want: b = [w for _, w in W[i:i + len(want)]]; return k, min(w["x0"] for w in b) - 3, min(w["top"] for w in b) - 3, max(w["x1"] for w in b) + 3, max(w["bottom"] for w in b) + 3
    return None
with pdfplumber.open("/tmp/handbook.pdf") as pdf:
    for q in ("The courier tries three times.", "Andaman, Lakshadweep, Ladakh", "A gift card is valid for 12 months", "Delivery on the moon is free"): print(f"{q:38}", (lambda f: f"page {f[0] + 1}, frame {tuple(round(x) for x in f[1:])}" if f else "not on any page → don't show it as a quote")(frame(pdf, q)))
    k, *box = frame(pdf, "The courier tries three times."); im = pypdfium2.PdfDocument("/tmp/handbook.pdf")[k].render(scale=2).to_pil(); d = ImageDraw.Draw(im, "RGBA"); d.rectangle([x * 2 for x in box], fill=(255, 230, 0, 90)); crop = im.crop((60, int(box[1] * 2) - 90, 620, int(box[3] * 2) + 90)); crop.save("/tmp/proof.png"); print("picture for the answer:", crop.size, "pixels")
size = {}
for fmt, kw in (("PNG", {}), ("JPEG", {"quality": 75}), ("WEBP", {"quality": 60})): b = io.BytesIO(); im.convert("RGB").save(b, fmt, **kw); size[fmt] = len(b.getvalue()) / 1024
print("\none page as a picture (1191 × 1684):", ", ".join(f"{k} {v:.0f} KB" for k, v in size.items())); rows = [("one vector per page, 1,024 numbers", 4), ("one per tile and word (ColPali: 1,030 × 128 numbers)", 1030 * 128 * 4 / 1024), ("  averaged to a third", 343 * 128 * 4 / 1024), ("  averaged and 1 bit per number", 343 * 128 / 8 / 1024), ("picture as WEBP", size["WEBP"]), ("plain text", 3)]
print(f"{'per page':54} KB    1 million pages"); [print(f"{n:54} {k:6.1f}  {k * 1024 * 1e6 / 1e9:7.1f} GB") for n, k in rows]
