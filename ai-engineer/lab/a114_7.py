# Purpose: switch off completely when nobody comes? For an internal tool with few questions: how much does it save, how many people wait for the start, depending on how long you wait before switching off and how long a start takes?
import numpy as np
def play(idle, cold, per_day=120, days=60, seed=0, price=359.):          # questions in little bursts during working hours; idle: minutes without a question until it's switched off; price: ₹ per hour for one card
    r = np.random.default_rng(seed); T = []
    for d in range(days):
        if d % 7 > 4: continue
        for b in r.uniform(9, 18, r.poisson(per_day / 6)): T += list(d * 24 + b + np.cumsum(r.exponential(.03, r.poisson(6))))
    T = np.sort(T); on, until, wait, hours = False, -1., 0, 0.
    for t in T:
        if t > until: wait += 1; hours += cold / 3600; until = t + cold / 3600 + idle / 60; hours += idle / 60
        else: hours += max(0, t + idle / 60 - until); until = max(until, t + idle / 60)
    return hours * price / days * 30, wait / len(T), len(T)
if __name__ == "__main__":
    full = 24 * 30 * 359.; print(f"an 8B model on one H100, 120 questions a day in the office; always on: ₹{full:,.0f} a month\noff after … min | start takes 4 min: ₹ a month, have to wait | start takes 20 s: ₹ a month, have to wait")
    for i in (2, 10, 30, 120): a, b = play(i, 240), play(i, 20); print(f"{i:15} | {a[0]:23,.0f}, {a[1]:4.0%}            | {b[0]:21,.0f}, {b[1]:4.0%}")
    n = 120 * 22; print(f"\nfor comparison, an interface: {n:,} questions a month × ₹0.196 = ₹{n * .196:,.0f}")
