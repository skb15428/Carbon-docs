# Purpose: a page as a scan: straight, grey, crooked, from a phone. How many words does the text recognition (OCR) get right, does straightening help, and do its own confidence values warn you?
import difflib, re, time, cv2, numpy as np, pypdfium2, pytesseract
from pytesseract import Output
rng = np.random.default_rng(0); pdf = pypdfium2.PdfDocument("/tmp/handbook.pdf"); page = pdf[1]
truth = re.findall(r"\w+", page.get_textpage().get_text_range()); img = cv2.cvtColor(np.array(page.render(scale=200 / 72).to_pil().convert("RGB")), cv2.COLOR_RGB2GRAY)
def turn(a, deg, fill=255): h, w = a.shape; return cv2.warpAffine(a, cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1), (w, h), borderValue=fill)
def scan(a, deg, noise, blur, dpi=200): a = turn(a, deg); a = cv2.resize(a, None, fx=dpi / 200, fy=dpi / 200, interpolation=cv2.INTER_AREA); a = cv2.GaussianBlur(a, (0, 0), blur) if blur else a; shade = np.linspace(1, .75, a.shape[1])[None]; return np.clip(a * shade * .9 + rng.normal(0, noise, a.shape), 0, 255).astype(np.uint8)
def straighten(a):                                                            # try angles: when the lines are level, the rows of pixels are clearly dark or light
    small = cv2.resize(255 - a, None, fx=.4, fy=.4, interpolation=cv2.INTER_AREA); small = np.where(small > np.median(small) + 40, small, 0).astype(np.uint8); best = max(np.arange(-5, 5.1, .25), key=lambda d: np.var(turn(small, d, 0).sum(1).astype(float))); return turn(a, best, int(np.median(a))), best
def clean(a): bg = cv2.medianBlur(cv2.dilate(a, np.ones((9, 9))), 41); return cv2.normalize(cv2.divide(a, bg, scale=255), None, 0, 255, cv2.NORM_MINMAX)            # take away shadows
def ocr(a): t = time.time(); d = pytesseract.image_to_data(a, config="--psm 3", output_type=Output.DICT); ok = [(w, float(c)) for w, c in zip(d["text"], d["conf"]) if w.strip() and float(c) >= 0]; return ok, time.time() - t
def words_right(found): f = re.findall(r"\w+", " ".join(found)); return sum(m.size for m in difflib.SequenceMatcher(None, truth, f, autojunk=False).get_matching_blocks()) / len(truth)
print(f"page with {len(truth)} words          words right | mean confidence | seconds")
kinds = {"clean scan, 200 dpi": (0, 4, 0, 200), "grey copy, 150 dpi": (.3, 10, .7, 150), "crooked by 3 degrees": (3, 8, .5, 200), "phone photo, 110 dpi": (2, 14, .9, 110)}
for name, (deg, noise, blur, dpi) in kinds.items():
    a = scan(img, deg, noise, blur, dpi); r, s = ocr(a); print(f"{name:26} as it is {words_right([w for w, _ in r]):6.0%} | {np.mean([c for _, c in r] or [0]):7.0f} | {s:.1f}")
    b, angle = straighten(a); b = clean(b); b = cv2.resize(b, None, fx=300 / dpi, fy=300 / dpi, interpolation=cv2.INTER_CUBIC); r, s = ocr(b); print(f"{'':26} repaired {words_right([w for w, _ in r]):6.0%} | {np.mean([c for _, c in r] or [0]):7.0f} | {s:.1f}   (turned by {angle:+.2f}°)")
