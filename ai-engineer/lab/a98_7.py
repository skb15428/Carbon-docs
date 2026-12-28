# Purpose: the exercise: prepare a picture before it goes to the model. Decides by task and height of the letters: shrink, send as it is, or cut into pieces; states tokens, price and the factor for calculating points back.
import math
def tokens(w, h, patch=28): return math.ceil(w / patch) * math.ceil(h / patch)
def plan(w, h, task, letter=None, edge=1568, most=1568, need=12, price=80, budget=20000):
    """w, h: pixels; task: 'what' (what is that?), 'read', 'click'; letter: height of the smallest letters in pixels; need: height the model needs to read"""
    fit = min(1, edge / max(w, h))
    while tokens(w * fit, h * fit) > most: fit *= .995
    if task == "what": f = min(fit, 768 / max(w, h)); return answer(w, h, f, 1, 1, "small copy is enough", price)
    if task == "click": return answer(w, h, fit, 1, 1, f"shrink it yourself, calculate points back: ÷ {fit:.3f}", price)
    assert letter, "for reading please say how high the smallest letters are"; f = min(1, need / letter)          # letters that are higher than necessary can be shrunk
    if letter < need * .75: return dict(action="blurred", note=f"letters only {letter} px high: scan again with at least {math.ceil(need / letter * 10) / 10} × the resolution", tokens=0, pieces=0, rupees=0.)
    if f <= fit: return answer(w, h, f, 1, 1, "one piece, letters high enough", price)
    nx, ny = next((a, b) for a, b in sorted(((a, b) for a in range(1, 9) for b in range(1, 9)), key=lambda t: (t[0] * t[1], abs(w / t[0] - h / t[1]))) if max(w * f / a, h * f / b) * 1.08 <= edge and tokens(w * f / a * 1.08, h * f / b * 1.08) <= most)
    r = answer(w, h, f, nx, ny, f"{nx} × {ny} pieces with 8% overlap", price); return {**r, "note": r["note"] + ("; over budget, look for the right page first" if r["tokens"] > budget else "")}
def answer(w, h, f, nx, ny, note, price): o = 1.08 if nx * ny > 1 else 1; t = tokens(w * f / nx * o, h * f / ny * o) * nx * ny; return dict(action="send", note=note, factor=round(f, 3), pieces=nx * ny, tokens=t, rupees=round(t * price / 1e6, 3))
if __name__ == "__main__":
    for name, a in {"phone photo, “which product is this?”": (4032, 3024, "what"), "invoice 300 dpi, letters 36 px": (2480, 3508, "read", 36), "the same with small print, 18 px": (2480, 3508, "read", 18), "contract as fax, 7 px": (850, 1100, "read", 7), "screen 2560 × 1440, click": (2560, 1440, "click")}.items(): r = plan(*a); print(f"{name:40} {r['pieces']} piece{'s' if r['pieces'] != 1 else ' '} | {r['tokens']:6,} tokens | ₹{r['rupees']:.2f} | {r['note']}")
    assert plan(4032, 3024, "what")["tokens"] < 800 and plan(2480, 3508, "read", 36)["pieces"] == 1 and plan(2480, 3508, "read", 18)["pieces"] > 1 and plan(850, 1100, "read", 7)["action"] == "blurred"; r = plan(2560, 1440, "click"); assert tokens(2560 * r["factor"], 1440 * r["factor"]) <= 1568
