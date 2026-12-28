# Purpose: when should an alarm ring? A year of daily costs with weekends, growth and three real incidents. Four rules: how quickly do they notice something, and how often do they ring for nothing?
import numpy as np
def year(seed=0):
    r = np.random.default_rng(seed); d = np.arange(365); n = 30000 * 1.002 ** d * np.where(d % 7 > 4, .45, 1.) * r.lognormal(0, .07, 365); n[r.choice(365, 6, replace=False)] *= 1.9          # six days with many visitors (sale): dear but fine
    per = .35 * r.lognormal(0, .03, 365); bad = np.zeros(365, bool)
    for a, f in ((60, 1.3), (170, 1.6), (290, 1.22)): per[a:a + 14] *= f; bad[a:a + 14] = True          # a new version makes every question dearer, for two weeks if nobody notices
    return n * per, per, n, bad
def rule(name, cost, per, n):
    A = np.zeros(365, bool)
    for t in range(28, 365):
        if name == "fixed sum": A[t] = cost[t] > 15000
        if name == "yesterday": A[t] = cost[t] > 1.3 * cost[t - 1]
        if name == "weekday": A[t] = cost[t] > 1.25 * np.median(cost[[t - 7, t - 14, t - 21, t - 28]])
        if name == "per question": A[t] = per[t] > 1.12 * np.median(per[t - 28:t])
    return A
if __name__ == "__main__":
    print("rule                                             | incidents found | days until then | false alarms a year | ₹ lost before the alarm"); Y = [year(s) for s in range(20)]
    for n, k in (("more than ₹15,000 a day", "fixed sum"), ("30% more than yesterday", "yesterday"), ("25% more than usual on this weekday", "weekday"), ("cost per question 12% above the last four weeks", "per question")):
        found, days, false, lost = [], [], [], []
        for cost, per, q, bad in Y:
            A = rule(k, cost, per, q); false.append((A & ~bad).sum())
            for a in (60, 170, 290): h = np.flatnonzero(A[a:a + 14]); found.append(len(h) > 0); days.append(h[0] + 1 if len(h) else 14); lost.append(sum(cost[a:a + days[-1]] - q[a:a + days[-1]] * .35))
        print(f"{n:48} | {np.mean(found):15.0%} | {np.mean(days):15.1f} | {np.mean(false):19.1f} | {np.mean(lost):,.0f}")
