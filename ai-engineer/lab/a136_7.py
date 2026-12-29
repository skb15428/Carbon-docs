# Purpose: solution to the exercise: what does a failure cost, and which interval for saving is the cheapest?
import math
def failure_cost(cards, every_h, save_h, restart_h, price=359): return cards * price * (every_h / 2 + save_h + restart_h)          # on average half an interval is lost
def plan(cards, hours, save_h, restart_h=.25, one=20000, price=359):
    m = one / cards; every = math.sqrt(2 * save_h * m); fails = hours / m; saving = hours / every * save_h * cards * price; broken = fails * failure_cost(cards, every, save_h, restart_h, price)
    return dict(failures=round(fails, 1), save_every_h=round(every, 2), saving=round(saving), failures_cost=round(broken), share=round((saving + broken) / (hours * cards * price), 3))
if __name__ == "__main__":
    for c in (8, 64, 1024): p = plan(c, 720, 2 / 60); print(f"{c:5} cards, 30 days: {p['failures']:5} failures, save every {p['save_every_h']:5} h; saving ₹{p['saving']:,} + failures ₹{p['failures_cost']:,} = {p['share']:.1%} of the bill")
    a, b = plan(1024, 720, 2 / 60), plan(1024, 720, 5 / 3600); print(f"1,024 cards, saving in the background (5 s): {b['share']:.1%} instead of {a['share']:.1%}, ₹{(a['share'] - b['share']) * 720 * 1024 * 359:,.0f} saved")
    assert a["failures"] == 36.9 and 1.1 < a["save_every_h"] < 1.2 and b["share"] < a["share"]
