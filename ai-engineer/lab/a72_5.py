# Purpose: the exercise as a small tool: a table you can read by hand. For every wrong answer: question, what was right, what was found, what was answered, and a guess at the cause that you then correct yourself. Writes a CSV file for the spreadsheet.
import csv, os, tempfile
from collections import Counter
from rag_first import P, Q, answer, refused, right, search
from shop import DOCS
text = {p[0]: p[3] for p in P}; rows = []
for q, pat, want, kind in Q:
    hits = search(q); a = answer(q, hits); ok = right(a, pat) if want else refused(a)
    if ok: continue
    ids = [h[0] for h in hits]; place = next((i + 1 for i, h in enumerate(ids) if h in want), 0); gold = right(answer(q, [p for p in P if p[0] in want]), pat) if want else False
    rows.append({"question": q, "kind": kind, "answer": a, "right passage": (text[want[0]] if isinstance(want, list) else text[next(iter(want))]) if want else "-", "place": place or "not found", "perfect passage helps": "yes" if gold else "no", "guess": "should refuse" if not want else "search" if not place else "distraction" if gold else "reading", "my verdict": "", "what would help": ""})
path = os.path.join(tempfile.gettempdir(), "failures.csv")
with open(path, "w", newline="", encoding="utf8") as f: w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
print(f"{len(rows)} failures written, columns: {', '.join(rows[0])}\n")
for r in rows[:12]: print(f"[{r['guess']:11}] {r['question']}\n     passage: {r['right passage'][:128]}\n     answer:  {r['answer'][:128]}")
print("\nfirst guess:", dict(Counter(r["guess"] for r in rows)))
