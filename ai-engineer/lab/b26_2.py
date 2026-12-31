# Purpose: a credit ledger with expiring grants: grant, spend and balance, where calls can arrive out of time order. Credits that expire soonest are spent first; a spend is accepted only if the whole timeline still adds up. Compared with spending the oldest grant first, on 1,000 invented customers.
import heapq, random
class Ledger:
    def __init__(self, soonest_first=True): self.grants, self.spends, self.soonest = [], [], soonest_first
    def _replay(self, until=None, extra=None):
        """Replay every event in time order; return (credits left at `until`, spends that couldn’t be covered)."""
        ev = [(t, 0, ("grant", gid, amt, exp)) for gid, amt, t, exp in self.grants]            # grants before spends at the same moment
        ev += [(t, 1, ("spend", amt)) for amt, t in self.spends + ([extra] if extra else [])]
        live, short = [], []                                                                    # heap of [key, expiry, id, left]
        for t, _, e in sorted(ev, key=lambda x: x[:2]):
            if until is not None and t > until: break
            live = [g for g in live if g[1] > t]; heapq.heapify(live)                          # expired at t: not usable at t
            if e[0] == "grant": heapq.heappush(live, [e[3] if self.soonest else t, e[3], e[1], e[2]])
            else:
                need = e[1]
                while need and live:
                    g = live[0]; take = min(need, g[3]); g[3] -= take; need -= take
                    if g[3] == 0: heapq.heappop(live)
                if need: short.append((t, need))
        at = until if until is not None else float("inf")
        return sum(g[3] for g in live if g[1] > at), short
    def grant(self, gid, amount, t, expires): self.grants.append((gid, amount, t, expires)); return "OK"
    def spend(self, amount, t, check=True):
        _, short = self._replay(extra=(amount, t)) if check else (0, [])
        if short: return f"REFUSED: {short[0][1]} credits short at t={short[0][0]}"
        self.spends.append((amount, t)); return "OK"
    def balance(self, t): return self._replay(until=t)[0]

L = Ledger()
for call in [("grant", "welcome", 100, 0, 30), ("grant", "promo", 50, 10, 20), ("spend", 60, 15), ("balance", 15), ("balance", 25),
             ("spend", 95, 26), ("spend", 30, 12), ("balance", 15), ("spend", 20, 8), ("balance", 15)]:
    out = getattr(L, call[0])(*call[1:]); print(f"  {call[0]:7} {str(call[1:]):22} → {out}")

old = Ledger(soonest_first=False)                                              # same calls, oldest grant spent first
for g in L.grants: old.grant(*g)
for s in L.spends: old.spend(*s)
print(f"\nbalance at t=25: soonest-expiring first {L.balance(25)}, oldest first {old.balance(25)}")

rng = random.Random(0); cmp = {True: [0, 0, 0], False: [0, 0, 0]}                # wasted credits, refused spends, spends
for c in range(1000):
    grants = [("plan", 100, 0, 90)] + [(f"promo{i}", rng.choice([20, 50]), t := rng.randrange(0, 80), t + 10) for i in range(rng.randrange(1, 4))]
    spends = [(rng.randrange(10, 30), rng.randrange(0, 90)) for _ in range(rng.randrange(3, 7))]   # a 100-credit plan for 90 days, short promotions
    for policy in (True, False):
        led = Ledger(policy)
        for g in grants: led.grant(*g)
        for s in sorted(spends, key=lambda s: s[1]): cmp[policy][1] += led.spend(*s) != "OK"; cmp[policy][2] += 1
        cmp[policy][0] += sum(a for _, a, _, _ in grants) - sum(a for a, _ in led.spends)
for policy, name in ((True, "soonest-expiring first"), (False, "oldest grant first")):
    w, r, n = cmp[policy]; print(f"{name:23} credits expired unused {w:6,}   spends refused {r:4} of {n}")

calls = [("grant", f"g{i}", 40, i * 5, i * 5 + 20) for i in range(10)] + [("spend", 15, i * 4 + 1) for i in range(12)]
when = lambda c: c[3] if c[0] == "grant" else c[2]
ordered, shuffled = Ledger(), Ledger(); refused = {}
for name, led, order in (("in time order", ordered, sorted(calls, key=when)), ("shuffled", shuffled, rng.sample(calls, len(calls)))):
    refused[name] = sum(getattr(led, c[0])(*c[1:]) != "OK" for c in order)
print(f"\nthe same 22 calls: refused in time order {refused['in time order']}, shuffled {refused['shuffled']} (a spend arrived before the grant that pays for it)")
late = Ledger()
for c in rng.sample(calls, len(calls)):
    if c[0] == "grant": late.grant(*c[1:])
for a, t in rng.sample(ordered.spends, len(ordered.spends)): late.spend(a, t, check=False)
print(f"the same accepted events, recorded in another order: balances at t = 0..60 agree: {all(ordered.balance(t) == late.balance(t) for t in range(61))}")
