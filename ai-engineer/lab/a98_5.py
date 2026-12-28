# Purpose: pictures of screens: the model names a point in the picture that IT sees. If the picture was shrunk on the way, the point has to be calculated back, otherwise the click goes astray. Tested in a real browser with 60 controls of three sizes, a wide screen, and an eye that's about 5 pixels off (assumed).
import math, random
from playwright.sync_api import sync_playwright
W, H = 2560, 1440; SIZES = {"large button": (140, 44), "menu entry": (110, 28), "small icon": (20, 20)}
def build(rng):          # 20 controls of each size, spread over the screen
    out, taken = [], []
    for kind, (w, h) in SIZES.items():
        while sum(k == kind for k, *_ in out) < 20:
            x, y = rng.randrange(10, W - w - 10), rng.randrange(10, H - h - 10)
            if all(x + w < a or a + c < x or y + h < b or b + d < y for a, b, c, d in taken): taken.append((x, y, w, h)); out.append((kind, x, y, w, h))
    return out
def shrink(w, h, edge=1568, most=1568): f = min(1, edge / max(w, h)); n = lambda f: math.ceil(w * f / 28) * math.ceil(h * f / 28); return next(f * .998 ** i for i in range(2000) if n(f * .998 ** i) <= most)          # what a standard model gets to see
def clicks(page, C, f, back, blur=5., zoom=False, seed=1):          # f: how much the picture is shrunk; back: calculate back or not
    r = random.Random(seed); hit = {k: 0 for k in SIZES}
    for i, (kind, x, y, w, h) in enumerate(C):
        cx, cy = x + w / 2, y + h / 2
        if zoom: g = 1.; px, py = cx + r.gauss(0, blur), cy + r.gauss(0, blur)          # second look: only the surroundings, at full size
        else: px, py = round(cx * f + r.gauss(0, blur)), round(cy * f + r.gauss(0, blur)); g = 1 / f if back else 1.
        page.evaluate("window.got = ''"); page.mouse.click(px * g, py * g); hit[kind] += page.evaluate("window.got") == f"b{i}"
    return hit
if __name__ == "__main__":
    C = build(random.Random(5)); html = "".join(f"<button id=b{i} onclick='window.got=this.id' style='position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;padding:0;overflow:hidden'>{k[0]}</button>" for i, (k, x, y, w, h) in enumerate(C)); f = shrink(W, H)
    print(f"screen {W} × {H}; a model with at most 1,568 tokens sees {W * f:.0f} × {H * f:.0f} ({f:.0%})\n{'hit, of 20 each':52}" + " | ".join(SIZES))
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); g = b.new_page(viewport={"width": W, "height": H}); g.set_content(html)
        for n, a in (("point used as it comes", dict(f=f, back=False)), ("calculated back (÷ " + f"{f:.2f})", dict(f=f, back=True)), ("finer model, sees 97%", dict(f=shrink(W, H, 2576, 4784), back=True)), ("shrunk, but a second look at the surroundings", dict(f=f, back=True, zoom=True))): h = clicks(g, C, **a); print(f"{n:52}" + " | ".join(f"{h[k]:{len(k)}}" for k in SIZES))
        b.close()
