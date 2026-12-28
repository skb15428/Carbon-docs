# Purpose: a semantic layer. The company's numbers are defined once, in code. The model no longer writes SQL, it only chooses from a menu (which number, grouped by what, which filter); the program builds the query. Fixed format, so it can't invent anything.
import json, re
from lab import ask
from a68_db import Q, make, rows, same
OI = "order_items i join orders o on o.id=i.order_id join customers c on c.id=o.customer_id"; OK = "o.status<>'cancelled'"
METRICS = {"customers": ("count(*)", "customers c", ""), "orders": ("count(*)", "orders o join customers c on c.id=o.customer_id", ""), "revenue": ("sum(i.qty*i.unit_price)", OI, OK), "pieces_sold": ("sum(i.qty)", OI, OK), "returns": ("count(*)", "returns r join orders o on o.id=r.order_id join customers c on c.id=o.customer_id", ""), "refund_total": ("sum(r.refund)", "returns r join orders o on o.id=r.order_id join customers c on c.id=o.customer_id", ""),
           "active_customers": ("count(distinct o.customer_id)", "orders o join customers c on c.id=o.customer_id", OK + " and o.ordered_on>='2026-04-01'"), "average_order_value": ("sum(i.qty*i.unit_price)*1.0/count(distinct o.id)", OI, OK), "average_product_price": ("avg(p.price)", "products p", ""), "product_price": ("max(p.price)", "products p", "")}
GROUP = {"none": "", "city": "c.city", "level": "c.level", "customer": "c.id", "product": "{p}"}; VALUES = {"city": ["Pune", "Mumbai", "Nagpur", "Bengaluru", "Delhi", "Nashik"], "level": ["Silver", "Gold", "Platinum"], "status": ["delivered", "shipped", "packed", "cancelled", "open"], "payment": ["UPI", "card", "cash"], "reason": ["defective", "wrong item", "changed mind", "damaged"], "month": [f"2026-0{m}" for m in range(1, 7)]}
MENU = {"type": "object", "properties": {"number": {"enum": list(METRICS)}, "group_by": {"enum": list(GROUP)}, "filter_field": {"enum": ["none", "product", *VALUES]}, "filter_value": {"type": "string", "maxLength": 14}, "only_top": {"type": "integer", "minimum": 0, "maximum": 10}}, "required": ["number", "group_by", "filter_field", "filter_value", "only_top"]}
def choose(q): return json.loads(ask("Translate the question into a choice from this menu.\nnumber: " + ", ".join(METRICS) + "\ngroup_by: none, city, level, customer, product (only for questions such as which, who, per)\nfilter_field: none, product, " + "; ".join(f"{k} ({', '.join(v)})" for k, v in VALUES.items()) + '\nonly_top: 0 = all, 1 = the highest one, 3 = the first three\n\nQuestion: How many orders came from Delhi?\n{"number": "orders", "group_by": "none", "filter_field": "city", "filter_value": "Delhi", "only_top": 0}\nQuestion: Which product brought the most revenue?\n{"number": "revenue", "group_by": "product", "filter_field": "none", "filter_value": "", "only_top": 1}\n\nQuestion: ' + q, max_tokens=80, response_format={"type": "json_object", "schema": MENU}))
MONTHS = dict(zip(VALUES["month"], "january february march april may june".split()))
def check(m, q):                                                              # trust, but verify: a filter value has to occur in the question, and grouping needs a word such as "which" or "per"
    low, v = q.lower(), str(m["filter_value"]); ok = MONTHS.get(v, v.lower()) in low if v else False
    if m["filter_field"] != "none" and not ok: m = {**m, "filter_field": "none", "filter_value": ""}
    if m["group_by"] != "none" and not re.search(r"which|who|per |each|best", low): m = {**m, "group_by": "none"}
    if m["group_by"] != "none" and m["only_top"] == 0 and re.search(r"most|best|highest", low): m = {**m, "only_top": next((n for n, w in ((2, "two"), (3, "three"), (5, "five")) if w in low), 1)}
    return m
def build(m):                                                                 # the program writes the SQL: joins, definitions and permitted values are its business
    number, table, where = METRICS[m["number"]]; alias = "r.product_code" if "returns" in table else "i.product_code" if "items" in table else "p.code"; g = GROUP[m["group_by"]].format(p=alias); w = [where] if where else []; f, v = m["filter_field"], m["filter_value"]
    if f in VALUES and v in VALUES[f]: w.append({"city": f"c.city='{v}'", "level": f"c.level='{v}'", "status": "o.status in ('packed','shipped')" if v == "open" else f"o.status='{v}'", "payment": f"o.pay_method='{ {'cash': 'COD'}.get(v, v)}'", "reason": f"r.reason='{v}'", "month": f"o.ordered_on like '{v}%'"}[f])
    if f == "product" and re.fullmatch(r"[A-Z]{2}-\d+", v): w.append(f"{alias}='{v}'")
    show = {"c.id": "c.name"}.get(g, g); return f"select {show + ', ' if g else ''}{number} from {table}" + (" where " + " and ".join(w) if w else "") + (f" group by {g}" if g else "") + (f" order by {number} desc limit {m['only_top']}" if g and m["only_top"] else "")
if __name__ == "__main__":
    db = make(); C = [choose(q) for q, _ in Q]
    def mark(M):
        out = []
        for (q, s), m in zip(Q, M):
            try: r = rows(db, build(m))
            except Exception: r = None
            out.append(r is not None and same(r, rows(db, s)))
        return out
    raw, ok = mark(C), mark([check(m, q) for m, (q, _) in zip(C, Q)]); print(f"24 questions, tiny model: it chooses from the menu {sum(raw)} right, with the program's checks {sum(ok)} right"); m = check(C[16], Q[16][0]); print("\nexample:", Q[16][0], "\n  choice:       ", json.dumps(C[16]), "\n  after checks: ", json.dumps(m), "\n  SQL:          ", build(m))
    print("\nstill wrong:"); [print(f"  {q} → {m['number']}, by {m['group_by']}, {m['filter_field']}={m['filter_value']}") for (q, _), m0, o in zip(Q, C, ok) if not o for m in [check(m0, q)]]
