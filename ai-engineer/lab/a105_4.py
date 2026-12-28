# Purpose: reserved for years, by the hour, or left-over capacity that can be taken away at any time (spot)? The cheapest mixture for a load that goes up and down over the day. And what an interruption costs, if you're prepared for it or not.
import numpy as np
RES, HOUR, SPOT = 2.2, 3.99, 1.6          # $ per card and hour: reserved for a year, on demand, spot (December 2026, H100, rough middle values)
if __name__ == "__main__":
    h = np.arange(24); need = np.round(2 + 6 * np.exp(-((h - 11.5) / 2.2) ** 2) + 8 * np.exp(-((h - 20) / 1.8) ** 2)).astype(int) * 2; print("cards needed by hour:", " ".join(map(str, need)))
    cost = lambda r, spot=0.: sum(r * RES + max(0, n - r) * ((1 - spot) * HOUR + spot * SPOT * 1.08) for n in need)          # spot: share of the peaks on spot machines, 8% lost through interruptions
    print(f"\nreserved | cost per day, rest by the hour | rest half on spot"); [print(f"{r:8} | ${cost(r):6,.0f}                         | ${cost(r, .5):,.0f}") for r in (0, 4, 6, 8, 12, need.max())]
    best = min(range(0, need.max() + 1, 2), key=cost); print(f"\nbest: reserve {best}. Rule: reserve a card if it's needed for more than {RES / HOUR:.0%} of the hours")
    r = np.random.default_rng(0); T = r.exponential(6., 4000); print(f"\na night job of 20 hours on spot, interrupted every 6 hours on average:")
    def job(save, load=.1, n=2000):          # save: hours between two saved states
        out = []
        for _ in range(n):
            t = done = 0.
            while done < 20: run = r.exponential(6.); got = min(20 - done, run); t += got + load; done = done + got if got < run else done + got - (got % save if save else got + done)
            out.append(t)
            if t > 2000: break
        return np.mean(out)
    [print(f"  saved every {f'{int(s * 60)} minutes' if s else 'never':12}: {job(s, n=2000 if s else 60):5.1f} hours, ${job(s, n=2000 if s else 60) * SPOT:.0f}") for s in (.25, 1, 4)]; print(f"  on demand, without interruption: 20 hours, ${20 * HOUR:.0f}")
