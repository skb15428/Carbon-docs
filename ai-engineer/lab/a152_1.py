# Purpose: three ways to deliver the same forecast: at night for everybody (batch), when somebody asks (real time), or whenever something happens (streaming). What does each cost, how old is the number, and for which question does it fit?
CUST, ASKED, EVENTS, MS = 2_000_000, 90_000, 6_000_000, 3.0          # customers, of whom so many come by a day; events a day (clicks, orders); computing time of one forecast
def batch(rows_per_s=60_000, rupees_h=40): h = CUST / rows_per_s / 3600; return h * rupees_h * 30 + 2_000, 12 * 60, CUST          # 33 seconds a night, plus a small table for the results
def live(peak=6, per_core=1000 / MS * .5, rupees_h=6): cores = max(2, ASKED / 86400 * peak / per_core); return cores * 2 * rupees_h * 24 * 30 + 9_000, .05 / 60, ASKED          # × 2: a second machine in case one fails; ₹9,000: a small online table for the inputs
def stream(per_core=1000 / MS * .5, peak=6, rupees_h=6): cores = EVENTS / 86400 * peak / per_core; return cores * 2 * rupees_h * 24 * 30 + 70_000, .05, EVENTS          # + the machinery for the stream
if __name__ == "__main__":
    print("way        | ₹ a month | number's age on average | forecasts a day | of those looked at")
    for n, (c, age, k) in (("batch", batch()), ("real time", live()), ("streaming", stream())): print(f"{n:10} | {c:9,.0f} | {f'{age / 60:.0f} hours' if age >= 60 else f'{age * 60:.0f} s' if age * 60 >= 1 else 'under 1 s':23} | {k:15,} | {min(1, ASKED / k):.0%}")
    print("\nwho gets a voucher by mail tomorrow?      → batch (nobody's waiting for it)\nis this payment fraud?                     → real time (the answer's needed in 100 ms, with values of this minute)\nwarn when a machine begins to run hot       → streaming (nobody asks, something happens)")
