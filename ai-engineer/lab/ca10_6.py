# Purpose: one click, one query, ₹5,000. In a data warehouse you pay for what's read. We estimate beforehand from columns and days, stop the dear ones, and see what small summary tables and remembered answers bring. BigQuery's price: $6.25 per TiB, $1 = ₹90.
import random
RUPEES = 6.25 * 90; COLS = dict(day=8, user_id=16, page=60, event=20, city=12, device=30, payload=900, amount=8); ROWS = 60_000_000          # events per day, 730 days kept
def bytes_(cols, days): return ROWS * days * sum(COLS[c] for c in (COLS if cols == "*" else cols))
def price(cols, days): return bytes_(cols, days) / 2 ** 40 * RUPEES
QUERIES = {"select * … limit 10": ("*", 730), "visitors per city, 2 years": (["day", "user_id", "city"], 730), "the same, last 30 days": (["day", "user_id", "city"], 30), "from the daily summary": (None, 0)}
def month(limit, summary, memory, n=60_000, seed=0):          # 45% of the questions are asked again and again
    r = random.Random(seed); s = stopped = 0; seen = set()
    for _ in range(n):
        k = int(r.paretovariate(1.1)) if r.random() < .45 else 10**6 + r.randrange(10**9); q = random.Random(k); days, wide = q.choice([1, 7, 30, 30, 90, 365, 730]), q.random() < .08; easy = q.random() < .7
        if memory and k in seen: continue
        seen.add(k); p = .02 if summary and easy else price("*" if wide else ["day", "user_id", "city"], days)
        if limit and p > limit: stopped += 1; continue
        s += p
    return s, stopped / n
if __name__ == "__main__":
    [print(f"{n:27} {bytes_(c, d) / 2 ** 40 if d else .0001:8.3f} TiB  ₹{price(c, d) if d else .06:9,.2f}") for n, (c, d) in QUERIES.items()]; print("\n60,000 questions a month                       | ₹ lakh | stopped"); [print(f"{n:46} | {s / 1e5:6.2f} | {x:.1%}") for n, a in {"just run them": (0, 0, 0), "limit ₹200 per question": (200, 0, 0), "+ remember answers until new data arrive": (200, 0, 1), "+ daily summary for the usual ones": (200, 1, 1)}.items() for s, x in [month(*a)]]
