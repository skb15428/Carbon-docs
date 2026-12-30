# Purpose: the picture's finished, now it has to get to the phone. How large is it in which format (two real photos)? What does keeping it cost, compared with painting it again? And a link that only works for an hour and for this one picture.
import hashlib, hmac, io, time
import numpy as np
from PIL import Image
from sklearn.datasets import load_sample_images
def packed(img, fmt, **kw): b = io.BytesIO(); t = time.perf_counter(); img.save(b, fmt, **kw); t = time.perf_counter() - t; d = np.asarray(Image.open(io.BytesIO(b.getvalue())).convert("RGB"), float) - np.asarray(img, float); return len(b.getvalue()), 10 * np.log10(255 ** 2 / max((d ** 2).mean(), 1e-9)), t
SECRET = b"never in the app"
def link(user, pic, now, hours=1): e = int(now + hours * 3600); return f"/p/{pic}?u={user}&e={e}&s={hmac.new(SECRET, f'{user}|{pic}|{e}'.encode(), hashlib.sha256).hexdigest()[:16]}"
def opens(url, user, now):
    pic, q = url[3:].split("?"); q = dict(a.split("=") for a in q.split("&")); good = hmac.new(SECRET, f"{q['u']}|{pic}|{q['e']}".encode(), hashlib.sha256).hexdigest()[:16]
    return "wrong seal" if not hmac.compare_digest(good, q["s"]) else "too late" if now > int(q["e"]) else "somebody else's" if user != q["u"] else "opens"
if __name__ == "__main__":
    P = [Image.fromarray(i).resize((1024, 1024), Image.LANCZOS) for i in load_sample_images().images]; W = {"PNG": ("PNG", {}), "JPEG 90": ("JPEG", dict(quality=90)), "WebP 80": ("WEBP", dict(quality=80)), "AVIF 60": ("AVIF", dict(quality=60)), "preview 256, WebP": ("WEBP", dict(quality=60))}; size = {}
    print("format              | KB per picture | difference from the original (dB, higher is closer) | time"); 
    for n, (f, kw) in W.items(): R = [packed(p.resize((256, 256)) if "256" in n else p, f, **kw) for p in P]; size[n] = sum(r[0] for r in R) / 2; print(f"{n:19} | {size[n] / 1024:14,.0f} | {('exactly the same' if n == 'PNG' else f'{sum(r[1] for r in R) / 2:.0f} dB'):51} | {sum(r[2] for r in R) / 2 * 1000:4.0f} ms")
    GB, OUT, PAINT = 2.1, 7.6, .5; print(f"\nper million pictures, each looked at 4 times (₹{GB} per GB and month, ₹{OUT} per GB delivered)\nformat    | keeping for a year | delivering | painting again when needed"); [print(f"{n:9} | ₹{size[n] * 1e6 / 1e9 * GB * 12:16,.0f} | ₹{size[n] * 4e6 / 1e9 * OUT:8,.0f} | ₹{PAINT * 1e6:,.0f}") for n in ("PNG", "WebP 80", "AVIF 60")]
    a = link("asha", "pic-77", 1000); print("\n" + a); [print(f"   {n:38} → {opens(u, w, t)}") for n, u, w, t in (("Asha, half an hour later", a, "asha", 2800), ("Asha, the next day", a, "asha", 90_000), ("Ravi got the link from somewhere", a, "ravi", 2800), ("number of the picture changed to 78", a.replace("77", "78"), "asha", 2800), ("end date moved by hand", a.replace("e=4600", "e=9999999"), "asha", 90_000))]
