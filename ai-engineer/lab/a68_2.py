# Purpose: from the question to the SQL. How much does the model need to know: only tables and columns, everything we have (values, definitions, examples), or only what fits this question? Plus an attempt to repair broken queries. Marked by the result, not by the text.
import re, sqlite3, numpy as np
from lab import ask, embed
from a68_db import Q, SCHEMA, make, rows, same
db = make(); VALUES = "\n".join(f"{t}.{c} is one of: {', '.join(repr(r[0]) for r in rows(db, f'select distinct {c} from {t} order by 1'))}" for t, c in (("customers", "city"), ("customers", "level"), ("orders", "status"), ("orders", "pay_method"), ("returns", "reason"))) + "\nproducts.code looks like 'MX-410'. Dates look like '2026-05-14'. Prices are whole rupees."
TERMS = "revenue = sum(order_items.qty * order_items.unit_price) for orders whose status is not 'cancelled'\nopen order = status 'packed' or 'shipped'\nactive customer = at least one order since 2026-04-01 that is not cancelled\ncash = pay_method 'COD'\nreturn rate of a product = number of returns / number of delivered order_items"
SHOTS = [("How many orders came in March 2026?", "SELECT COUNT(*) FROM orders WHERE ordered_on >= '2026-03-01' AND ordered_on < '2026-04-01'"), ("How many orders per city?", "SELECT c.city, COUNT(*) FROM orders o JOIN customers c ON c.id = o.customer_id GROUP BY c.city"), ("Which product brought the most revenue?", "SELECT i.product_code FROM order_items i JOIN orders o ON o.id = i.order_id WHERE o.status <> 'cancelled' GROUP BY i.product_code ORDER BY SUM(i.qty * i.unit_price) DESC LIMIT 1")]
NOTES = VALUES.split("\n")[:-1] + ["definition: " + t for t in TERMS.split("\n")]; NV = embed(NOTES, "minilm"); SV = embed([a for a, _ in SHOTS], "minilm"); FORMAT = VALUES.split("\n")[-1]
def write(q, know="tables", error=None):
    notes, shots = [], []
    if know == "all": notes, shots = NOTES + [FORMAT], SHOTS
    if know == "fitting": e = embed([q], "minilm")[0]; notes = [NOTES[i] for i in np.argsort(-(NV @ e))[:2]] + [FORMAT]; shots = [SHOTS[int(np.argmax(SV @ e))]]                     # look up: which notes and which example resemble the question?
    p = f"SQLite tables:\n{SCHEMA}\n" + ("\nNotes:\n" + "\n".join(notes) + "\n" if notes else "") + ("\nExample:\n" + "\n".join(f"Question: {a}\nSQL: {b}" for a, b in shots) + "\n" if shots else "")
    t = ask(p + f"\nQuestion: {q}\n" + (f"This SQL failed: {error[0]}\nError: {error[1]}\nWrite a corrected version.\n" if error else "") + "SQL:", "You write one SQLite SELECT statement that answers the question. Write only the SQL.", max_tokens=140); return re.sub(r"```(sql)?|^SQL:", "", t).strip().split(";")[0].strip()
def run(q, repair=False, **kw):
    s = write(q, **kw)
    for k in range(2):
        try: return s, rows(db, s), None, k
        except sqlite3.Error as e:
            if not repair or k: return s, None, str(e), k
            s = write(q, error=(s, e), **kw)
if __name__ == "__main__":
    print(f"24 questions, tiny model       right result | runs, but wrong | error"); keep = {}
    for name, kw in (("tables and columns only", {}), ("+ everything we know", dict(know="all")), ("+ only what fits the question", dict(know="fitting")), ("  the same, one repair attempt", dict(know="fitting", repair=True))):
        R = keep[name] = [run(q, **kw) for q, _ in Q]; ok = [r[1] is not None and same(r[1], rows(db, s)) for r, (_, s) in zip(R, Q)]; bad = sum(r[1] is None for r in R); print(f"{name:32} {sum(ok):10} | {len(Q) - sum(ok) - bad:15} | {bad:5}")
    print("\nruns, looks good, is wrong:")
    for (q, s), r in [x for x in zip(Q, keep["tables and columns only"]) if x[1][1] and not same(x[1][1], rows(db, x[0][1]))][:4]: print(f"  {q}\n    {' '.join(r[0].split())[:140]}\n    → {str(r[1])[:46]}, right would be {str(rows(db, s))[:40]}")
