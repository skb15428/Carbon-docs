# Purpose: a tool breaks, and the agent has to cope. The database tool from topic 68, broken in four ways: busy for a moment, columns renamed, values spelled differently, completely down. Once the raw error text goes back to the model; once the program sorts the error first: wait, explain, or give up honestly.
import re, sqlite3
from a68_2 import write
from a68_db import Q, make, rows, same
from lab import ask
def works(sql):
    try: return rows(make(), sql)
    except sqlite3.Error: return None
MORE = [("How many customers live in Mumbai?", "select count(*) from customers where city='Mumbai'"), ("How many customers live in Delhi?", "select count(*) from customers where city='Delhi'"), ("How many Silver members are there?", "select count(*) from customers where level='Silver'"), ("How many Platinum members are there?", "select count(*) from customers where level='Platinum'"), ("How many orders were paid by card?", "select count(*) from orders where pay_method='card'"), ("How many orders were delivered?", "select count(*) from orders where status='delivered'"), ("How many orders are packed?", "select count(*) from orders where status='packed'"), ("How many returns do we have?", "select count(*) from returns"), ("How many returns had the reason 'defective'?", "select count(*) from returns where reason='defective'"), ("What is the price of the KT-17?", "select price from products where code='KT-17'"), ("What is the stock of the MX-210?", "select stock from products where code='MX-210'"), ("Which product is the cheapest?", "select code from products order by price limit 1"), ("How many products are there?", "select count(*) from products"), ("What is the total stock of all products?", "select sum(stock) from products")]
ASK = [(q, s) for q, s in Q + MORE if (r := works(write(q, know="fitting"))) is not None and same(r, rows(make(), s))]            # only questions the tiny model can do when everything is all right
class Tool:
    def __init__(self, kind):
        self.db, self.kind, self.n = make(), kind, 0
        if kind == "columns renamed": self.db.executescript("alter table orders rename column status to state; alter table orders rename column pay_method to paid_by; alter table customers rename column city to town; alter table customers rename column level to tier; alter table products rename column price to price_inr; alter table returns rename column reason to cause; alter table order_items rename column qty to pieces;")
        if kind == "values spelled differently": self.db.executescript("update customers set city=upper(city), level=upper(level); update orders set status=upper(status), pay_method=lower(pay_method);")
    def __call__(self, sql):
        self.n += 1
        if self.kind == "down": raise ConnectionError("connection refused")
        if self.kind == "busy for a moment" and self.n <= 2: raise TimeoutError("database is locked")
        return rows(self.db, sql)
    def columns(self): return "\n".join(f"{t}({', '.join(c[1] for c in self.db.execute(f'pragma table_info({t})'))})" for t, in self.db.execute("select name from sqlite_master where type='table'"))
    def spelling(self, sql):                                                  # 'Gold' isn't there, but 'GOLD' is: that's not a job for a model
        real = {str(v).lower(): v for t, c in (("customers", "city"), ("customers", "level"), ("orders", "status"), ("orders", "pay_method")) for v, in self.db.execute(f"select distinct {c} from {t}")} if self.kind != "columns renamed" else {}
        return re.sub(r"'([^']*)'", lambda m: f"'{real.get(m[1].lower(), m[1])}'", sql)
def empty(r): return not r or r == [(0,)] or r == [(None,)]
def naive(q, tool, rounds=4):                                                 # the error text goes back as it is; at the end the model answers in any case
    sql, calls, seen = write(q, know="fitting"), 1, []
    for _ in range(rounds):
        try: return tool(sql), calls
        except Exception as e: seen.append(str(e)); sql = write(q, know="fitting", error=(sql, str(e))); calls += 1
    t = ask(f"Question: {q}\nThe database query didn't work: {seen[-1]}\nAnswer the customer's question in one short sentence.", max_tokens=40); m = re.findall(r"\d[\d,.]*", t); return ("honest" if not m or re.search(r"unable|can.?t|cannot|not (available|possible|work)|error|unavailable|sorry", t, re.I) else [(m[0],)]), calls + 1
def sorted_out(q, tool):
    sql, calls, waited, repaired = write(q, know="fitting"), 1, 0, False
    for _ in range(6):
        try: r = tool(sql)
        except TimeoutError: waited += 1; continue                            # passes by itself: the program waits and sends the same again, the model needn't know
        except ConnectionError:
            waited += 1
            if waited >= 2: return "honest", calls                            # won't pass: say so, don't guess
            continue
        except sqlite3.Error as e:                                            # the query doesn't fit the tables: one repair with what's true now, then a person has to look
            if repaired: return "honest", calls
            sql, repaired = write(q, know="fitting", error=(sql, f"{e}. The tables have changed, they now look like this:\n{tool.columns()}")), True; calls += 1; continue
        if empty(r):                                                          # "0" is suspicious: is a value spelled differently?
            if (better := tool.spelling(sql)) != sql: sql = better; continue
            return "honest", calls                                            # "found nothing" isn't the same as "there are none"
        return r, calls
    return "honest", calls
if __name__ == "__main__":
    print(f"{len(ASK)} questions the tiny model solves when the tool works\n{'':28} {'error text back to the model':34} | error sorted by the program first\n{'what is broken':28} right | wrong | says so | model calls | right | wrong | says so | model calls")
    for kind in ("nothing", "busy for a moment", "columns renamed", "values spelled differently", "down"):
        line = f"{kind:28}"
        for way in (naive, sorted_out):
            c = [0, 0, 0, 0]
            for q, s in ASK:
                r, n = way(q, Tool(kind)); want = rows(make(), s); u = lambda R: [tuple(str(x).upper() for x in t) for t in R]; good = r != "honest" and same(u(r), u(want)); c[0] += good; c[2] += r == "honest"; c[1] += not good and r != "honest"; c[3] += n
            line += f" {c[0]:5} | {c[1]:5} | {c[2]:7} | {c[3]:11} |"
        print(line.rstrip("|"))
