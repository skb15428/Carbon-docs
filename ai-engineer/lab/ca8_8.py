# Purpose: solution to the exercise: the desk that decides about a claim. It knows only three answers: “pay”, “ask” and “a person”. There's no “refuse” in the code at all, so nobody can switch it on by mistake. And every answer has its reasons with it.
def decide(claim, limit=50_000, sure=.9):
    why = []; need = [f for f in ("policy", "date", "photos", "estimate") if not claim.get(f)]
    if need: return "ask", [f"missing: {f}" for f in need]          # missing papers are asked for, never a reason to refuse
    if claim.get("against"): why += [f"speaks against it: {c}" for c in claim["against"]]
    if claim["amount"] > limit: why.append(f"over ₹{limit:,}")
    if claim.get("sure", 0) < sure: why.append(f"only {claim.get('sure', 0):.0%} sure")
    if claim.get("photo_used"): why.append(f"photo already in claim {claim['photo_used']}")
    if claim.get("injured"): why.append("somebody's hurt")
    return ("person", why) if why else ("pay", [f"clause {claim['clause']}", f"₹{claim['amount']:,}", f"{claim['sure']:.0%} sure"])
if __name__ == "__main__":
    ok = dict(policy="48213075", date="2026-05-02", photos=3, estimate=14_200, amount=8_940, sure=.96, clause="4.2")
    for n, c in {"bumper": ok, "without photos": {**ok, "photos": 0}, "delivering parcels": {**ok, "against": ["6.1 trade"]}, "expensive": {**ok, "amount": 82_000}, "old photo, unsure": {**ok, "photo_used": 5521, "sure": .6}}.items(): a, w = decide(c); print(f"{n:19} → {a:6} | {'; '.join(w)}")
    import itertools; A = {decide(dict(policy=p, date="x", photos=f, estimate=1, amount=a, sure=s, clause="4.2", against=g, injured=i))[0] for p, f, a, s, g, i in itertools.product(("", "1"), (0, 2), (900, 90_000), (.1, .99), ([], ["6.1"]), (0, 1))}; assert A == {"pay", "ask", "person"}; print("64 combinations tried, answers that occur:", sorted(A))
