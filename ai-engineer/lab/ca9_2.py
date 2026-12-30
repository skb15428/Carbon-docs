# Purpose: three ways to read a page: take the text out of the PDF, recognise it (OCR), or let a model look at the picture. Measured with 240 invoices: which page needs which way? And why does a photo give 0%, although everybody can read it?
import numpy as np
from papers import FIELDS, KINDS, read, table
PRICE = {"text from the PDF": .001, "recognise (OCR)": .02, "model looks at the page": .30}          # ₹ per page: own computer, own computer, vision model (about 1,500 tokens in, 300 out)
def sure(g): return min(c for _, c in g.values())          # the least sure field
if __name__ == "__main__":
    A, B = read(), read(clean=True); a, b = table(A), table(B); print("page           | how many | all fields right, as it comes | light evened out | seconds"); [print(f"{k:14} | {a[k][0]:8} | {a[k][1]:29.0%} | {b[k][1]:16.0%} | {a[k][3]:.2f} → {b[k][3]:.2f}") for k in KINDS]
    ok = np.array([all(g[x][0] == t[x] for x in FIELDS) for t, _, g, _ in B]); s = np.array([sure(g) for _, _, g, _ in B]); kind = np.array([k for _, k, _, _ in B]); n = len(B); print("\nroute: text in the PDF → take it out; otherwise recognise; if a field's less sure than … → a model looks at it (assumed to be right in 97%)\nlimit | to the model | all pages: right | ₹ per 1,000 pages")
    for lim in (0, 40, 70, 85, 101): m = (kind != "text") & (s < lim); r = np.where(m, .97, ok).mean(); c = np.where(kind == "text", PRICE["text from the PDF"], PRICE["recognise (OCR)"]) + m * PRICE["model looks at the page"]; print(f"{lim if lim < 101 else 'all':>5} | {m.mean():12.0%} | {r:16.1%} | {c.mean() * 1000:.0f}")
    print(f"model for every page, no router: 97.0% | {PRICE['model looks at the page'] * 1000:.0f}")
