# Purpose: 8 cards, one 70B model: one server over all 8, two over 4, or four over 2? The larger the slice, the quicker for one person, but the more talking. How many people per second does each division serve in time, and what's left if a card breaks?
from gpusim import GPU, report, run, work
from a112_2 import L, LINK, D
def server(n): return GPU(weights=70., bw=2010. * n, flop=.99e15 * n, room=80 * n * .9 - 70 - 2 * n, fixed=.002 + 2 * L * (3e-6 * (1 + n / 8)))          # talking between the cards over NVLink is in “fixed”
def play(n, rate, cards=8, seed=0): k = cards // n; R = sorted(work(rate, 150, seed), key=lambda r: r.t); [run(R[i::k], server(n), chunk=2048, until=260) for i in range(k)]; return report(R, 150)
def most(n, cards=8, tpot=.05):
    a, b = .2, 60.
    for _ in range(8): m = (a * b) ** .5; q = play(n, m, cards); a, b = (m, b) if q["ok"] * q["n"] / q["all"] >= .95 else (a, m)
    return a
if __name__ == "__main__":
    print("8 × H100, one 70B model in FP8\ndivision      | tokens/s for one person | room for notes | people/s in time | after one card breaks")
    for n in (2, 4, 8): k = 8 // n; g = server(n); m = most(n); left = most(n, 8 - n) if k > 1 else 0.; print(f"{k} × {n} cards   | {1 / g.step(0, 1, 1200):23.0f} | {g.room * k:11.0f} GB | {m:16.1f} | {left:.1f} ({left / m:.0%})")
