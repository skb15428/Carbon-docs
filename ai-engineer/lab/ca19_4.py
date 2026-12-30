# Purpose: used at 23:58, message arrived at 00:07. In between the free credit ran out. From which pot is it paid? If you book in the order of arrival the balance depends on chance. If you sort by when it really happened it's always the same. And how long do you wait until you close a month?
import random
def balance(events, by):          # events: (happened, arrived, kind, amount, until); returns what's left at the end
    pots, debt = [], 0
    for h, a, kind, x, until in sorted(events, key=lambda e: (e[0 if by == "happened" else 1], e[2] != "credit")):
        now = h if by == "happened" else a
        if kind == "credit": k = min(debt, x) if by != "happened" else 0; debt -= k; pots.append([x - k, until]); continue
        for p in sorted((p for p in pots if p[1] >= now), key=lambda p: p[1]): k = min(p[0], x); p[0] -= k; x -= k
        debt += x
    return sum(p[0] for p in pots if p[1] >= 1440) - debt
def day(r):          # minutes of a day; the free credit ends at midnight (1440), half the use happens in the evening
    E = [(0, 0, "credit", 300, 1439), (0, r.randrange(0, 30), "credit", 500, 99_999)] + [(720, 720 + r.choice([0, 0, 40]), "credit", 100, 1439)]
    for _ in range(30): h = r.choice([r.randrange(5, 1440), r.randrange(1300, 1440)]); E.append((h, h + late(r), "use", r.randrange(5, 19), 0))
    return E
def late(r): u = r.random(); return r.random() * .2 if u < .97 else r.uniform(1, 30) if u < .995 else r.uniform(60, 3000)          # minutes: nearly always at once, sometimes a machine was away for half an hour, rarely for two days
if __name__ == "__main__":
    r = random.Random(0); D = [day(r) for _ in range(2000)]; true = [balance([(h, h, *e) for h, _, *e in E], "happened") for E in D]
    print("2,000 accounts, one day\n\nbooked by                | same balance as if every message had come at once | largest difference"); [print(f"{n:25}| {sum(balance(E, b) == t for E, t in zip(D, true)) / 2000:48.1%} | {max(abs(balance(E, b) - t) for E, t in zip(D, true))} credits") for n, b in (("when it arrived", "arrived"), ("when it happened", "happened"))]
    L = [late(r) for _ in range(400_000)]; print("\nhow long do you wait before a day's closed?"); [print(f"   {n:9}: {sum(l > m for l in L) / len(L):.3%} come even later → on the next bill, as an entry of their own") for n, m in (("5 minutes", 5), ("1 hour", 60), ("24 hours", 1440), ("48 hours", 2880))]
