# Purpose: five teams share a monthly budget. On the 12th at 2 in the night an agent of one team gets stuck in a loop. How much does it cost, depending on which limits the gateway has?
import numpy as np
TEAM = dict(shop=9000, support=6000, search=4000, data=3000, lab=1500)          # ₹ a day, usual
BUDGET = {t: v * 30 * 1.2 for t, v in TEAM.items()}
def play(rule, seed=0):          # hour by hour through a month; the loop spends ₹6,000 an hour until somebody or something stops it
    r = np.random.default_rng(seed); spent = {t: 0. for t in TEAM}; day = dict(spent); loop, stop, blocked = 0., None, {t: 0 for t in TEAM}
    for h in range(720):
        if h % 24 == 0: day = {t: 0. for t in TEAM}
        for t, v in TEAM.items():
            x = v / 24 * (1 + .8 * np.sin((h % 24 - 9) / 24 * 2 * np.pi)) * r.lognormal(0, .2); bug = t == "lab" and h >= 11 * 24 + 2 and stop is None; y = 6000. if bug else 0.
            lim = min(BUDGET[t] - spent[t] if rule != "none" else 1e18, 3 * v - day[t] if rule in ("day", "hour") else 1e18, 4 * v / 24 if rule == "hour" else 1e18)
            if x + y > max(0, lim): blocked[t] += 1; k = max(0., lim) / (x + y); x, y = x * k, y * k
            spent[t] += x + y; day[t] += x + y; loop += y
            if bug and h >= 11 * 24 + 9.5: stop = h          # at half past nine somebody sees it
    return loop, sum(spent.values()), blocked["lab"]
if __name__ == "__main__":
    print(f"usual: ₹{sum(TEAM.values()) * 30:,} a month\nlimits                              | the loop cost | whole month | hours in which the lab was blocked")
    for n, k in (("none, the bill comes at the end", "none"), ("per team and month", "month"), ("+ at most 3 × a usual day", "day"), ("+ at most 4 × a usual hour", "hour")): a = play(k); print(f"{n:35} | ₹{a[0]:12,.0f} | ₹{a[1]:10,.0f} | {a[2]}")
