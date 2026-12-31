# Purpose: handle noise and bad scans: the same 40 invoices spoiled seven ways (blur, tilt, faint ink, heavy JPEG, noise, low resolution), read as they are, then after a repair step: stronger contrast, a noise filter when speckled, straightening when tilted.
import numpy as np
from PIL import Image, ImageFilter, ImageOps
from b24_1 import DOCS, FIELDS, draw, ocr_tesseract, extract_rules, same
from invoices import spoil, KINDS

def straighten(im):                                                         # try angles; text rows give the sharpest light/dark stripes when level
    small = ImageOps.invert(im.resize((im.width // 4, im.height // 4))).point(lambda v: 255 if v > 60 else 0)
    best = max(np.arange(-10, 10.5, .5), key=lambda a: np.var(np.asarray(small.rotate(a, fillcolor=0), np.float32).sum(1)))
    return im.rotate(best, expand=True, fillcolor=255), best
def repair(im):
    im = ImageOps.autocontrast(im, cutoff=1)                                # faint ink → full black and white range
    if np.abs(np.asarray(im, np.float32) - np.asarray(im.filter(ImageFilter.MedianFilter(3)), np.float32)).mean() > 8: im = im.filter(ImageFilter.MedianFilter(3))   # speckled? smooth it
    turned, angle = straighten(im)
    return turned if abs(angle) >= 1 else im                                # leave level scans alone
def score(make_image):
    R = [(t, extract_rules(ocr_tesseract(make_image(t, d, k)))) for k, (t, d) in enumerate(DOCS)]
    return np.mean([same(f, p.get(f), t[f]) for t, p in R for f in FIELDS]), np.mean([all(same(f, p.get(f), t[f]) for f in FIELDS) for t, p in R])
if __name__ == "__main__":
    print(f"{'scan':9} | fields right as is | whole invoices | after repair: fields | whole invoices")
    for kind in KINDS:
        f0, d0 = score(lambda t, d, k: spoil(draw(t, d), kind, k)); f1, d1 = score(lambda t, d, k: repair(spoil(draw(t, d), kind, k)))
        print(f"{kind:9} | {f0:12.0%}       | {d0:9.0%}      | {f1:14.0%}       | {d1:9.0%}")
    _, a = straighten(spoil(draw(*DOCS[0]), "tilt 8°")); print(f"\nstraightening found {a:+.1f}° for a scan tilted by 8°")
