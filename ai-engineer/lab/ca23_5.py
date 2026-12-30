# Purpose: the check itself breaks down, for half an hour, at noon. Let everything through, or nothing? 18,000 messages, 90 of them dangerous. And a third way: a simple old rule as a stand-in, and it depends on what's at stake.
import random
def half_hour(way, n=18_000, seed=0):
    r = random.Random(seed); out = dict(danger=0, stopped=0, late=0)
    for _ in range(n):
        bad = r.random() < .005; stake = r.choices(["chat", "refund, mail", "public"], [.85, .1, .05])[0]          # what can happen with the answer?
        simple = r.random() < (.60 if bad else .012)          # the old list of words: finds 60%, wrongly stops 1.2%
        go = {"open": True, "shut": False, "stand-in": not simple, "by what's at stake": (not simple) if stake == "chat" else False}[way]
        if way == "by what's at stake" and stake != "chat": out["late"] += 1; continue          # goes into a queue and is dealt with afterwards
        out["danger"] += bad and go; out["stopped"] += (not bad) and not go
    return out
if __name__ == "__main__":
    print("the guard's gone for 30 minutes: 18,000 messages, about 90 of them dangerous\n\nway                              | dangerous ones get through | harmless ones stopped | done later")
    for n, w in (("everything through (open)", "open"), ("nothing through (shut)", "shut"), ("old word list as a stand-in", "stand-in"), ("+ refunds, mails, public: wait", "by what's at stake")): R = [half_hour(w, seed=s) for s in range(100)]; m = lambda k: sum(x[k] for x in R) / 100; print(f"{n:33}| {m('danger'):26.0f} | {m('stopped'):21,.0f} | {m('late'):,.0f}")
    r = random.Random(1); quiet = [sum(r.random() < .021 for _ in range(100)) for _ in range(10_000)]; print(f"\nhow does anybody notice that the guard's been “open” for three weeks? normally it stops 2.1 of 100. If it's stopped nothing for 300 messages in a row: by chance only once in {1 / (1 - .021) ** 300:,.0f} → alarm")
