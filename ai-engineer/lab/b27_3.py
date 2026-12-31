# Purpose: cleaning the pulled data in pandas, one logged step at a time: dates typed in three formats, city names spelt seventeen ways, staff test accounts, impossible quantities, cancelled orders and missing channels. Each step records how many rows it touched, and checks at the end make sure the result is what the steps promised.
import pandas as pd
cust, items = pd.read_parquet("/tmp/b27/customers.parquet"), pd.read_parquet("/tmp/b27/items.parquet")
log = []
def step(what, n, left): log.append((what, n, left))

FORMATS = {"2025-03-04": "%Y-%m-%d", "04/03/2025": "%d/%m/%Y", "4 Mar 2025": "%d %b %Y"}
d, seen = pd.Series(pd.NaT, index=cust.index, dtype="datetime64[us]"), {}
for example, f in FORMATS.items():                                             # each format named explicitly: no guessing
    p = pd.to_datetime(cust.signup_date, format=f, errors="coerce"); new = d.isna() & p.notna(); seen[example] = int(new.sum()); d = d.where(~new, p)
guess = pd.to_datetime(cust.signup_date, format="%m/%d/%Y", errors="coerce")       # what a month-first guess does to 04/03/2025
wrong = int((guess.notna() & cust.signup_date.str.contains("/") & (guess != d)).sum())
print("signup dates as typed: " + ", ".join(f"{n:,} like {ex}" for ex, n in seen.items()) + f"; read month-first, {wrong} of the second kind land on the wrong day")
cust["signup_date"] = d; step("signup dates: 3 formats parsed explicitly", int(d.notna().sum()), len(cust))

CITY = {"bangalore": "Bengaluru", "blr": "Bengaluru", "bombay": "Mumbai", "poona": "Pune", "new delhi": "Delhi", "madras": "Chennai"}
raw = cust.city.copy(); key = cust.city.str.strip().str.lower()
cust["city"] = key.map(CITY).fillna(key.str.title())
step(f"city: {raw.nunique()} spellings → {cust.city.nunique()} cities", int((raw != cust.city).sum()), len(cust))

test = cust.email.str.endswith(".test")
cust = cust[~test]; step("staff test accounts removed", int(test.sum()), len(cust))
before = len(items); items = items[items.customer_id.isin(cust.id)]; step("  … and their order rows", before - len(items), len(items))

bad = ~items.qty.between(1, 50)
print(f"quantities outside 1–50: {bad.sum()} rows: {items.qty[bad].value_counts().to_dict()}")
items = items[~bad]; step("quantity 0 or 999 (typos at the till) dropped", int(bad.sum()), len(items))
canc = items.status.eq("cancelled"); items = items[~canc]; step("cancelled orders left out", int(canc.sum()), len(items))
nul = items.channel.isna(); items = items.assign(channel=items.channel.fillna("unknown")); step("missing channel → “unknown” (kept)", int(nul.sum()), len(items))
items = items.assign(order_date=pd.to_datetime(items.order_date), cut=pd.to_datetime(items.cut), spend=items.qty * items.unit_price)
step("types: dates, numbers; spend = qty × price", 0, len(items))

print(f"\n{'step':48} {'touched':>8} {'rows left':>10}")
for what, n, left in log: print(f"{what:48} {n:8,} {left:10,}")
assert cust.signup_date.notna().all() and set(cust.city) == {"Bengaluru", "Mumbai", "Pune", "Delhi", "Chennai", "Hyderabad"}
assert not cust.email.str.endswith(".test").any() and items.qty.between(1, 50).all() and (items.unit_price > 0).all()
assert items.order_date.lt(items.cut).all() and items.channel.notna().all()
print("checks after cleaning: dates all parsed, 6 cities, no test accounts, quantities 1–50, prices > 0, no order on or after its cut-off: all true")
cust.to_parquet("/tmp/b27/customers_clean.parquet"); items.to_parquet("/tmp/b27/items_clean.parquet")
