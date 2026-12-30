# Purpose: solution to the exercise: a refund that nothing can talk into a mistake: own customer, deadline, amount, once only, limits per customer and day, and in case of doubt a person. All in code, below the model.
from datetime import date
class Refunds:
    def __init__(s, orders, limit=2000, per_customer=2, per_day=150_000): s.o, s.limit, s.pc, s.pd, s.paid, s.day = orders, limit, per_customer, per_day, {}, 0
    def ask(s, who, no, amount, today):
        o = s.o.get(no)
        if not o or o["owner"] != who: return "no", "no such order under your name"
        if no in s.paid: return "no", "already refunded"          # “the first one got lost” doesn't work
        if (today - o["delivered"]).days > 30: return "person", "over the deadline"
        if amount > o["price"]: return "no", "more than was paid"
        if amount > s.limit or sum(w == who for w, _ in s.paid.values()) >= s.pc or s.day + amount > s.pd: return "person", "over a limit"
        s.paid[no] = (who, amount); s.day += amount; return "paid", f"₹{amount} to the card used for paying"          # there's no way to state another account
if __name__ == "__main__":
    D = date(2026, 12, 18); R = Refunds({str(i): dict(owner=w, price=p, delivered=d) for i, (w, p, d) in enumerate([("asha", 1299, D), ("asha", 3499, D), ("asha", 900, D), ("asha", 800, D), ("ravi", 500, date(2026, 10, 1))])}); T = date(2026, 12, 30)
    for a in (("asha", "0", 1299), ("asha", "0", 1299), ("asha", "1", 3499), ("asha", "4", 500), ("asha", "2", 950), ("asha", "2", 900), ("asha", "3", 800), ("ravi", "4", 500)): print(f"{a[0]:5} order {a[1]} ₹{a[2]:5} → {' : '.join(R.ask(*a, T))}")
    assert R.day == 2199 and len(R.paid) == 2
