# Purpose: how much does proper reading bring? The same PDF, once as plain text cut every 60 words, once with columns, headings and tables recognised. Then the same questions to both.
import re, numpy as np, pdfplumber
from pypdf import PdfReader
from lab import ask, embed
from shop import DOCS, Q, right
from make_pdf import make                                                     # prints the handbook in two columns, as companies do (file in the lab folder)
names = [n for n, d in DOCS.items() if d[2] == "all" and n != "returns-2025"]; make("/tmp/handbook.pdf", names)
raw = " ".join(p.extract_text() for p in PdfReader("/tmp/handbook.pdf").pages); w = raw.split(); plain = [" ".join(w[i:i + 60]) for i in range(0, len(w), 50)]                                                     # simple: all the text, 60 words each, 10 overlapping
def table_md(rows): rows = [[" ".join((c or "").split()) for c in r] for r in rows]; return "\n".join("| " + " | ".join(r) + " |" for r in [rows[0], ["---"] * len(rows[0])] + rows[1:])
def read(path):                                                               # structure: page → column → lines with font size; tables separately, headers and footers away
    out = []; title = head = ""; text = []
    def close():
        if text: out.append((title, head, "\n".join(text)))
        text.clear()
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            for x0, x1 in ((30, page.width / 2), (page.width / 2, page.width - 30)):
                col = page.crop((x0, 34, x1, page.height - 34)); tables = col.find_tables(); items = [(t.bbox[1], "table", t.extract()) for t in tables]
                for l in col.filter(lambda o: not any(t.bbox[0] <= o.get("x0", 0) <= t.bbox[2] and t.bbox[1] - 1 <= o.get("top", 0) <= t.bbox[3] for t in tables)).extract_text_lines(): items.append((l["top"], round(l["chars"][0]["size"], 1), l["text"]))
                for _, kind, t in sorted(items, key=lambda i: i[0]):
                    if kind == 15: close(); title, head = t, ""                 # large type = title, medium = heading: the page says what belongs together
                    elif kind == 11: close(); head = t
                    elif kind == "table": text.append(table_md(t))
                    else: text.append(t)
    close(); return [x for x in out if x[1]]
good = read("/tmp/handbook.pdf"); texts = [f"{t}: {h}\n{b}" for t, h, b in good]; known = [x for x in Q if x[2] and x[3] != "staff"]
print("plain text, passage 9:   ", plain[8][:170], "…\nwith structure, 13th:    ", texts[12].replace("\n", " ⏎ ")[:230], "…\n")
print(f"{'':22} passages | answer among 4 hits | answered right (of {len(known)}) | table questions")
for name, T in (("plain text, 60 words", plain), ("with structure", texts)):
    V = embed(T); f, a = [], []
    for q, pat, src, kind in known: hits = [T[i] for i in np.argsort(-(V @ embed([q], kind="query")[0]))[:4]]; f.append(any(right(h, pat) for h in hits)); s = "\n\n".join(f"[{i + 1}] {h}" for i, h in enumerate(hits)); a.append(right(ask(f"Question: {q}\n\nSources:\n{s}\n\nQuestion: {q}\nAnswer in one short sentence with the exact numbers from the sources.", "You are the assistant of the shop Kaveri Home. Answer only from the sources. If the sources are about something else, say: I don't know.", max_tokens=80), pat))
    tb = [i for i, x in enumerate(known) if x[3] == "table"]; print(f"{name:22} {len(T):8} | {sum(f):19} | {sum(a):23} | {sum(a[i] for i in tb)} of {len(tb)}")
