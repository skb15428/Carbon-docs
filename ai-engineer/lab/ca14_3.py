# Purpose: “Aapka account band ho jayega, OTP bhejo.” Half Hindi, half English, in Latin letters; or the text isn't in the post at all but in a picture. What do an English and a multilingual model find, and what does reading the pictures bring?
import io, numpy as np, pytesseract
from PIL import Image, ImageDraw, ImageFont
from matplotlib import font_manager as fm
from ca14_1 import fit, tidy
from lab import embed
from posts import posts
F = ImageFont.truetype(fm.findfont("DejaVu Sans"), 26)
def poster(t, r):          # the post as a picture: coloured background, text broken into lines, saved as a poor JPEG
    im = Image.new("RGB", (620, 220), tuple(int(x) for x in r.integers(150, 255, 3))); d = ImageDraw.Draw(im); L, line = [], ""
    for w in t.split(): L, line = (L + [line], w) if len(line) + len(w) > 34 else (L, (line + " " + w).strip())
    [d.text((24, 24 + 38 * i), x, font=F, fill=(20, 20, 40)) for i, x in enumerate(L + [line])]; b = io.BytesIO(); im.save(b, "JPEG", quality=30); return Image.open(b)
if __name__ == "__main__":
    A, B = posts(600, seed=1, part=0), posts(300, seed=2, part=1); ya, y = (np.array([p["kind"] != "fine" for p in P]) for P in (A, B)); hi = np.array([p["hindi"] for p in B]); print("model                      | English posts: found, wrongly removed | Hindi-English: found, wrongly removed")
    for n, m in (("English (bge)", "bge"), ("multilingual (e5)", "e5")): f = fit(embed([tidy(p["text"]) for p in A], model=m), ya.astype(float)); R = f(embed([tidy(p["text"]) for p in B], model=m)) > .5; print(f"{n:26} | {R[y & ~hi].mean():23.0%}, {R[~y & ~hi].mean():12.0%} | {R[y & hi].mean():21.0%}, {R[~y & hi].mean():.0%}")
    r = np.random.default_rng(0); C = [p for p in B if p["kind"] != "fine" and not p["hidden"]][:40]; T = [" ".join(pytesseract.image_to_string(poster(p["text"], r), config="--psm 6").split()) for p in C]; f = fit(embed([tidy(p["text"]) for p in A], model="e5"), ya.astype(float)); print(f"\n40 forbidden posts as a picture without a caption: found from the text 0%, after reading the picture {np.mean(f(embed([tidy(t) or 'empty' for t in T], model='e5')) > .5):.0%}\nread, for example: “{T[0]}”")
