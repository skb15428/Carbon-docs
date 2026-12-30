# Purpose: step 1: from a folder of files to the four best texts. Load with the details at the top, cut at the headings, search by meaning, then let a reranker put the best 20 in order. No library for RAG, only the models.
import glob, os, re, time, numpy as np
from lab import embed, rerank
from shop import DOCS, Q
FOLDER = "/tmp/shop"
def write_folder():          # the shop's handbook as 31 files, as they'd lie in a shared folder
    os.makedirs(FOLDER, exist_ok=True)
    for n, (title, date, who, text) in DOCS.items(): open(f"{FOLDER}/{n}.md", "w").write(f"title: {title}\ndate: {date}\nfor: {who}\n---\n{text}\n")
def load(folder=FOLDER):
    out = []
    for f in sorted(glob.glob(folder + "/*.md")):
        head, body = open(f).read().split("\n---\n", 1); d = dict(l.split(": ", 1) for l in head.splitlines()); out.append({"name": os.path.basename(f)[:-3], **d, "text": body})
    return out
def by_heading(doc): return [(f"{doc['name']}#{h}", doc, h, b.strip()) for h, b in (p.split("\n", 1) for p in re.split(r"\n?## ", doc["text"]) if p.strip())]
def by_size(doc, n=300, overlap=50): t = doc["text"]; return [(f"{doc['name']}@{i}", doc, "", t[i:i + n]) for i in range(0, len(t), n - overlap)]
class Library:
    def __init__(s, docs, cut=by_heading):
        newest = {}
        for d in docs: newest[d["title"].replace(" (old version)", "")] = max(newest.get(d["title"].replace(" (old version)", ""), ""), d["date"])
        s.parts = [p for d in docs for p in cut(d)]; s.text = [f"{p[1]['title']}: {p[2]}\n{p[3]}".replace(": \n", ":\n") for p in s.parts]; s.V = embed(s.text)
        s.ok = np.array([p[1]["for"] == "all" and p[1]["date"] == newest[p[1]["title"].replace(" (old version)", "")] and "(old version)" not in p[1]["title"] for p in s.parts])          # only what customers may read, only the newest version
    def search(s, q, k=4, wide=20, rr=True):
        sc = np.where(s.ok, s.V @ embed([q], kind="query")[0], -9); top = np.argsort(-sc)[:wide if rr else k]
        if rr: top = top[np.argsort(-rerank(q, [s.text[i] for i in top]))[:k]]
        return [s.parts[i] for i in top]
KNOWN = [x for x in Q if x[2] and x[3] != "staff"]
def hit(parts, q): return any(p[0] in q[2] for p in parts) if "#" in parts[0][0] else any(p[1]["name"] == q[2][0].split("#")[0] and all(re.search(rf"(?<![\d,.])(?:{x})", p[3], re.I) for x in q[1]) for p in parts)
if __name__ == "__main__":
    write_folder(); D = load(); print(f"{len(D)} files loaded, e.g. {D[0]['name']}: “{D[0]['title']}”, {D[0]['date']}, for {D[0]['for']}"); A, B = Library(D), Library(D, by_size); print(f"cut at the headings: {len(A.parts)} parts, of which customers may see {A.ok.sum()}; cut every 300 letters: {len(B.parts)} parts")
    for name, L, kw in (("headings, vectors, 4 best", A, dict(rr=False)), ("headings, vectors 20 → reranker → 4", A, {}), ("every 300 letters, vectors, 4 best", B, dict(rr=False)), ("every 300 letters, 20 → reranker → 4", B, {})):
        t = time.perf_counter(); h = [hit(L.search(q[0], **kw), q) for q in KNOWN]; t = (time.perf_counter() - t) / len(KNOWN); print(f"   {name:38} right text among the 4: {np.mean(h):4.0%}" + (f"   the reranker adds {t * 1000:.0f} ms a question" if kw.get("rr", True) else ""))
