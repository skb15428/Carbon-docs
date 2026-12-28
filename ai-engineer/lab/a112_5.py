# Purpose: one card breaks. If a model lies on 8 cards, the whole server stands still. A year simulated: how often does that happen, how much capacity is missing, how many answers are broken off, with 8 × 2, 4 × 4 or 2 × 8 cards?
import numpy as np
def year(cards_per, servers, need, mtbf=6000., repair=.75, spare_fast=True, seed=0, hours=8760):          # mtbf: hours until one card has a problem (GPU error, driver, network), on average; repair: hours until the server is back
    r = np.random.default_rng(seed); ev = []
    for s in range(servers): t = 0.
    for s in range(servers):
        t = r.exponential(mtbf / cards_per)
        while t < hours: ev.append((t, 1)); ev.append((t + repair, -1)); t += repair + r.exponential(mtbf / cards_per)
    down, last, short = 0, 0., 0.
    for t, d in sorted(ev): short += (t - last) * (servers - down < need); down += d; last = t
    return sum(d == 1 for _, d in ev), short
if __name__ == "__main__":
    print("16 cards, one year; one card has a problem every 6,000 hours on average, 45 minutes until the server is back\ndivision    | failures a year | one failure takes away | hours with less than 85% of the capacity")
    for c, s in ((2, 8), (4, 4), (8, 2)): X = [year(c, s, int(np.ceil(s * .85)), seed=i) for i in range(300)]; print(f"{s} × {c} cards | {np.mean([x[0] for x in X]):15.0f} | {1 / s:22.0%} | {np.mean([x[1] for x in X]):.1f}")
    print("\nbreaking off: 40 people per server with 2 cards; with 8 cards one failure hits", 40 * 4, "people at the same time\nwith a spare server of the same size: 8 × 2 needs 2 more cards (13%), 2 × 8 needs 8 (50%)")
