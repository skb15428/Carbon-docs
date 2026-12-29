# Purpose: how bad is it? A wrong answer, a leak and a runaway bill need different first moves. A function that says the level, who's woken up, and what's done in the first five minutes.
def level(harm=0, people=0, rs_per_hour=0, ongoing=True, data_out=False):          # harm: 0 annoying, 1 costs somebody something, 2 dangerous
    if harm == 2 or data_out or rs_per_hour > 100_000: return 1
    if harm == 1 and people > 50 or rs_per_hour > 10_000: return 2
    return 3 if ongoing else 4
FIRST = {"leak": "switch the function off, keep the log, privacy officer (the 72 hours are running)", "answer": "back to the last good version, warn the service desk", "cost": "set a limit per user, stop the loop, then look"}
WHO = {1: "on call + manager + privacy/security, at once, at night too", 2: "on call, within 15 minutes", 3: "team, on the same day", 4: "a ticket"}
CASES = [("assistant recommends a dangerous mixture of cleaners", "answer", dict(harm=2, people=3)), ("one customer sees another one's order", "leak", dict(harm=1, people=1, data_out=True)), ("answers promise 60 instead of 45 days", "answer", dict(harm=1, people=900)), ("agent goes round in circles", "cost", dict(rs_per_hour=38_000)), ("answers sound rude", "answer", dict(harm=0, people=400)), ("one wrong delivery date last week", "answer", dict(harm=0, people=1, ongoing=False))]
if __name__ == "__main__":
    for t, k, f in sorted(CASES, key=lambda c: level(**c[2])): l = level(**f); print(f"level {l}: {t}\n         wake: {WHO[l]}\n         first: {FIRST[k]}")
    print("\nin doubt take the higher level: going down afterwards costs nothing")
