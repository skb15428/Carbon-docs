# Purpose: a free place to try things out attracts people who don't want to try anything: they open 900 accounts and run their own service on it. One day, 6,000 honest people and three rings. Four fences, and who's left outside each of them?
import random
def people(seed=0):
    r = random.Random(seed); L = []
    for i in range(6000): office = r.random() < .3; L.append(dict(bad=False, want=int(min(400, r.lognormvariate(2.2, 1.1))), age=int(r.expovariate(1 / 60)), device=f"d{i if r.random() > .02 else i - 1}", net=f"office{r.randrange(40)}" if office else f"home{i}", card=r.random() < .35, spread=r.random() * .5 + .5))
    for ring, (n, devices, nets) in enumerate(((500, 6, 3), (300, 300, 12), (100, 100, 100))): L += [dict(bad=True, want=600, age=r.choice([0, 0, 1, 2, 20]), device=f"r{ring}-{k % devices}", net=f"rn{ring}-{k % nets}", card=False, spread=r.random() * .1) for k in range(n)]          # spread: how varied are the prompts? (a script always sends the same frame)
    return L
def day(rules, seed=0):
    P = people(seed); per = {}; got = {True: 0, False: 0}; want = {True: 0, False: 0}; hit = 0
    for p in sorted(P, key=lambda p: random.Random(p["device"] + p["net"]).random()):
        lim = 200
        if "grows" in rules: lim = 200 if p["card"] else min(200, 15 + 6 * p["age"])          # new accounts get little at first, it grows by the day; whoever leaves a card has everything at once
        if "device" in rules: lim = min(lim, 200 - per.get(p["device"], 0))          # all accounts on one device share one limit
        if "same frame" in rules and p["want"] > 30 and p["spread"] < .15: lim = min(lim, 20)          # hundreds of questions, always the same frame: that's a program, not a person
        if "net" in rules: lim = min(lim, 400 - per.get(p["net"], 0))
        g = max(0, min(p["want"], lim)); got[p["bad"]] += g; want[p["bad"]] += p["want"]; hit += not p["bad"] and g < min(p["want"], 200)
        for k in ("device", "net"): per[p[k]] = per.get(p[k], 0) + g
    return got, hit / 6000
if __name__ == "__main__":
    print("6,000 honest people, 900 false accounts in three rings; 200 questions a day free, ₹0.30 each\n\nfences                               | share of the rings | cost of the day | honest people who are held up")
    for n, R in (("only 200 per account", []), ("+ all accounts of a device together", ["device"]), ("+ per network (offices!)", ["device", "net"]), ("instead: limit grows with the days", ["device", "grows"]), ("+ always the same frame", ["device", "grows", "same frame"])): g, h = day(R); print(f"{n:37}| {g[True] / sum(g.values()):18.0%} | ₹{sum(g.values()) * .3:14,.0f} | {h:.1%}")
