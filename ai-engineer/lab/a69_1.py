# Purpose: searching in pictures of pages. Each page is photographed and cut into tiles; every tile gets a vector of its own, and each word of the question looks for its best tile (the idea of ColPali, here with text recognition instead of a vision model). Against one vector per page.
import numpy as np, pypdfium2, pytesseract
from lab import embed
from make_pdf import make
from shop import DOCS, Q, passages, right
names = [n for n, d in DOCS.items() if d[2] == "all" and n != "returns-2025"]; make("/tmp/handbook.pdf", names); pdf = pypdfium2.PdfDocument("/tmp/handbook.pdf"); COLS, ROWS = 2, 5
pages = [p.render(scale=2).to_pil().convert("L") for p in pdf]; text = [" ".join(p.get_textpage().get_text_range().split()) for p in pdf]; tiles = []
for k, im in enumerate(pages):
    w, h = im.size
    for c in range(COLS):
        for r in range(ROWS): t = " ".join(pytesseract.image_to_string(im.crop((c * w // COLS, max(0, r * h // ROWS - 25), (c + 1) * w // COLS, (r + 1) * h // ROWS + 25)), config="--psm 6").split()); tiles.append((k, c, r, t if len(t) > 15 else "empty"))
W, T = embed([t[:1800] for t in text], "minilm"), embed([t[3] for t in tiles], "minilm"); owner = np.array([t[0] for t in tiles]); src = {p[0]: p[3] for p in passages()}
def pages_of(s): key = " ".join(src[s].replace("|", " ").replace("---", "").split())[:28]; return {k for k, t in enumerate(text) if key[:22] in t.replace("|", " ")} or {k for k, t in enumerate(text) if DOCS[s.split("#")[0]][0] in t}
known = [(q, set().union(*(pages_of(s) for s in S))) for q, _, S, k in Q if S and k != "staff"]; E = embed([q for q, _ in known], "minilm"); one, many = [], []
for e, (q, good) in zip(E, known): a = W @ e; s = T @ e; b = np.array([s[owner == k].max() for k in range(len(pages))]); one.append(int(np.argmax(a)) in good); many.append(int(np.argmax(b)) in good)
print(f"{len(pages)} pages as pictures, {len(tiles)} tiles, {len(known)} questions. Right page first:\n  one vector per page    {sum(one):2}\n  one vector per tile    {sum(many):2}")
q = "What does shipping to Ladakh cost?"; s = T @ embed([q], "minilm")[0]; i = int(np.argmax(s)); k, c, r, t = tiles[i]; print(f"\n{q}\n  page {k + 1}, {'left' if c == 0 else 'right'} column, strip {r + 1} of {ROWS}: “{t[:110]}…”")
print(f"  a page as picture: {pages[0].size[0]} × {pages[0].size[1]} pixels")
