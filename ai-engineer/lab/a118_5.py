# Purpose: customers have several pots of credit: given for free until the end of the month, bought until next year. From which one is taken first? And where does the money go back to if an answer breaks off? Counted in whole millionths of a rupee, not with decimals.
import datetime as D, random
M = 1_000_000          # a rupee in millionths
class Credit:
    def __init__(s, order="expiry"): s.pots, s.order, s.book = [], order, []
    def add(s, day, amount, until, kind): s.pots.append(dict(id=len(s.pots), left=amount * M, bought=day, until=until, kind=kind))
    def have(s, day): return sum(p["left"] for p in s.pots if p["until"] >= day)
    def take(s, day, amount):          # returns from which pots it was taken, or None if there isn't enough: never half
        if s.have(day) < amount: return None
        parts, live = [], [p for p in s.pots if p["until"] >= day and p["left"]]; live.sort(key=lambda p: (p["until"], p["kind"] != "gift") if s.order == "expiry" else p["bought"] if s.order == "bought" else -p["left"])
        for p in live:
            x = min(p["left"], amount); p["left"] -= x; amount -= x; x and parts.append((p["id"], x))
            if not amount: break
        return parts
    def back(s, day, parts):          # back into the same pots; if one has run out in the meantime, seven days of grace
        for i, x in parts: p = s.pots[i]; p["left"] += x; p["until"] = max(p["until"], day + D.timedelta(7)) if p["until"] < day else p["until"]
def year(order, seed=0):
    r = random.Random(seed); C = Credit(order); d0 = D.date(2026, 1, 1); used = lost = 0; dead = set()
    C.add(d0, 5000, D.date(2027, 6, 30), "bought")
    for k in range(365):
        d = d0 + D.timedelta(k)
        if d.day == 1: C.add(d, 300, (d.replace(day=28) + D.timedelta(4)).replace(day=1) - D.timedelta(1), "gift")
        p = C.take(d, int(r.uniform(5, 25) * M)); used += sum(x for _, x in p or [])
        for q in C.pots:
            if q["until"] <= d and q["id"] not in dead: dead.add(q["id"]); lost += q["left"]
    return used // M, lost // M, sum(p["left"] for p in C.pots if p["kind"] == "bought") // M
if __name__ == "__main__":
    print("a year: ₹5,000 bought, ₹300 a month as a gift (until the end of the month), use about ₹15 a day\ntaken first …                  | used    | expired | of the bought money left"); [print(f"{n:30} | ₹{a:6,} | ₹{b:6,} | ₹{c:,}") for o, n in (("large", "from the largest pot"), ("bought", "what was bought first"), ("expiry", "what expires first")) for a, b, c in [year(o)]]
    C = Credit(); t = D.date(2026, 3, 31); C.add(t, 2, t, "gift"); C.add(t, 100, D.date(2027, 1, 1), "bought"); p = C.take(t, 5 * M); n = t + D.timedelta(1); C.back(n, p); print(f"\nan answer for ₹5 breaks off after midnight: taken from {[(C.pots[i]['kind'], x / M) for i, x in p]}, and back into the same pots; the gift may be used until {C.pots[0]['until']}")
    add = 0.
    for _ in range(1_000_000): add += .0137
    print("\n0.1 + 0.2 =", .1 + .2, "; a million answers of ₹0.0137 with decimals:", round(add, 9), " with whole millionths:", 13700 * 1_000_000 / M)
