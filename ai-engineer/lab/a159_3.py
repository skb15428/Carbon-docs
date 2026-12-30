# Purpose: “just connect it to our systems”. Three exports: shop, warehouse, service. The same customers, but different numbers, dates and phone numbers. How many find each other straight away, and after tidying up?
import csv, io, re
from datetime import datetime
SHOP = "order;date;phone\nKH-004211;03/12/2026;+91 98200 11223\nKH-004212;04/12/2026;098200-44556\nKH-004213;04/12/2026;9820077889\nKH-004214;05/12/2026;+91-98200-99001\nKH-004215;06/12/2026;98200 12121\n"; STORE = "ref,shipped\n4211,2026-12-04\nKH4212,2026-12-05\n0004213,2026-12-07\nKH-4214 ,2026-12-06\n4299,2026-12-06\n"; DESK = "tel|text\n9820011223|where is it?\n+919820044556|lamp broken\n0 98200 77889|thank you\n9820000000|wrong number\n"
def read(t, s): return list(csv.DictReader(io.StringIO(t), delimiter=s))
order = lambda s: str(int(re.sub(r"\D", "", s))); phone = lambda s: re.sub(r"\D", "", s)[-10:]
def join(a, b, ka, kb, fa=str, fb=str): d = {fb(x[kb]): x for x in b}; return [(x, d.get(fa(x[ka]))) for x in a]
if __name__ == "__main__":
    s, w, k = read(SHOP, ";"), read(STORE, ","), read(DESK, "|"); n = lambda J: sum(b is not None for _, b in J)
    print("found each other     as it comes | tidied up"); print(f"shop ↔ warehouse      {n(join(s, w, 'order', 'ref'))} of 5      | {n(join(s, w, 'order', 'ref', order, order))} of 5"); print(f"shop ↔ service        {n(join(s, k, 'phone', 'tel'))} of 5      | {n(join(s, k, 'phone', 'tel', phone, phone))} of 5")
    J = join(s, w, "order", "ref", order, order); print("\nnobody told us: order", next(a["order"] for a, b in J if b is None), "isn't in the warehouse, ref 4299 isn't in the shop → ask, don't guess"); d = datetime.strptime; print("and 03/12/2026 is", d(s[0]["date"], "%d/%m/%Y").strftime("%-d %B"), "or", d(s[0]["date"], "%m/%d/%Y").strftime("%-d %B") + "? The shipping date 4 December gives it away")
