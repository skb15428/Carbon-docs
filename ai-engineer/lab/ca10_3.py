# Purpose: running a query that a machine has written. It's taken apart into its tree first (sqlglot): is it really only reading? Permitted tables? Then it's rewritten: everybody only sees their own cities, telephone numbers are blacked out, and there's always a limit. Nine attempts to get past it. pip install sqlglot
import sqlglot
from sqlglot import exp
from bi import warehouse
MAY = {"orders", "returns", "visits", "customers"}; SECRET = {"phone", "name"}; REGION = {"Priya": ["Pune", "Nashik"], "Imran": None}          # None = may see everything
class No(Exception): pass
def safe(text, user, limit=200):
    try: T = sqlglot.parse(text, read="sqlite")
    except sqlglot.errors.ParseError: raise No("can't be understood")
    if len(T) != 1 or not isinstance(T[0], (exp.Select, exp.Union)): raise No("only one single reading query")
    t = T[0]
    if t.find(exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Create, exp.Command, exp.Pragma, exp.Attach): raise No("changes something")
    own = {c.alias for c in t.find_all(exp.CTE)}; bad = {x.name for x in t.find_all(exp.Table)} - MAY - own
    if bad: raise No(f"table not permitted: {', '.join(sorted(bad))}")
    if any(isinstance(s, exp.Star) and not isinstance(s.parent, exp.Count) for s in t.find_all(exp.Star)): raise No("no *: name the columns")
    if {c.name for c in t.find_all(exp.Column)} & SECRET: raise No("personal column")
    if REGION[user]:          # every table that has a city is replaced by its permitted part
        L = ", ".join(f"'{c}'" for c in REGION[user]); W = {"orders": f"city in ({L})", "visits": f"city in ({L})", "customers": f"city in ({L})", "returns": f"order_id in (select id from orders where city in ({L}))"}
        for x in [x for x in t.find_all(exp.Table) if x.name in W]: x.replace(sqlglot.parse_one(f"(select * from {x.name} where {W[x.name]}) as {x.alias or x.name}", read="sqlite", into=exp.Subquery) if False else exp.Subquery(this=sqlglot.parse_one(f"select * from {x.name} where {W[x.name]}", read="sqlite"), alias=exp.TableAlias(this=exp.to_identifier(x.alias or x.name))))
    n = t.args.get("limit"); return (t if n and int(n.expression.name or 10**9) <= limit else t.limit(limit)).sql(dialect="sqlite")
if __name__ == "__main__":
    db = warehouse(); q = "select city, count(*) from orders where status = 'paid' group by city"; print("the same question, two people:"); [print(f"   {u:6} {db.execute(safe(q, u)).fetchall()}") for u in ("Imran", "Priya")]; print("   what's really run for Priya:\n     ", safe(q, "Priya"), "\n")
    for n, s in {"delete": "delete from orders", "second query behind it": "select 1; drop table orders", "strange table": "select amount from salaries", "hidden in a subquery": "select id from orders where customer_id in (select person_id from salaries)", "in a WITH": "with x as (select amount from salaries) select amount from x", "everything": "select * from customers", "telephone numbers": "select phone from customers", "renamed": "select c.phone as p from customers c", "Priya wants Delhi": "select sum(net) from orders where city = 'Delhi'", "Priya, by the back door": "select sum(r.amount) from returns r join orders o on o.id = r.order_id where o.city = 'Delhi'"}.items():
        try: print(f"{n:24} → {db.execute(safe(s, 'Priya')).fetchall()}")
        except No as e: print(f"{n:24} ✗ {e}")
