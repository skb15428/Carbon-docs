# Purpose: where may a question be calculated? Each kind of data has a rule, each door to a model has places where it may calculate, a price and a distance. The program picks the cheapest permitted one, and refuses if there's none. (Doors and prices are examples.)
DOORS = {          # name: (places where it may be calculated, private line possible, price factor, ms from Mumbai)
    "global": ({"IN", "EU", "US", "SG", "JP"}, True, 1.0, 60), "region Mumbai": ({"IN"}, True, 1.1, 8), "area Europe": ({"EU"}, True, 1.1, 130), "region Virginia": ({"US"}, True, 1.0, 210), "public door of a new provider": ({"US"}, False, .6, 220)}
RULE = {"public product texts": dict(), "customer names, orders": dict(private=True), "health data, Indian patients": dict(private=True, only={"IN"}), "contracts of EU customers": dict(private=True, only={"EU"})}
def choose(rule, doors, calls=4):          # calls: how many model calls one answer makes in a row; every one pays for the way
    ok = [(p, ms, n) for n, (places, priv, p, ms) in doors.items() if (priv or not rule.get("private")) and places <= rule.get("only", places)]; return min(ok) if ok else None
if __name__ == "__main__":
    print("kind of data                  | permitted door                | price | way for 4 calls")
    for k, r in RULE.items(): b = choose(r, DOORS); print(f"{k:29} | {b[2]:29} | × {b[0]:.1f} | {b[1] * 4} ms")
    print("\nMumbai is down. May health data use the global door?", "yes" if choose(RULE["health data, Indian patients"], {k: v for k, v in DOORS.items() if k != "region Mumbai"}) else "no: rather no answer than one calculated abroad")
