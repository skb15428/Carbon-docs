# Purpose: where do the computers stand, and how many calls do they have to stand at once? The way of the sound for five cities, and an old formula from telephone engineering (Erlang) that says how many lines you need so that nobody hears “engaged”.
from math import radians, sin, cos, asin, sqrt
CITY = {"Mumbai": (19.1, 72.9), "Delhi": (28.6, 77.2), "Guwahati": (26.1, 91.7), "Kochi": (9.9, 76.3), "Srinagar": (34.1, 74.8)}; SITE = {"Mumbai": (19.1, 72.9), "Singapore": (1.35, 103.8), "Virginia": (39.0, -77.5)}
def km(a, b): (p, l), (q, m) = [tuple(map(radians, x)) for x in (a, b)]; return 12742 * asin(sqrt(sin((q - p) / 2) ** 2 + cos(p) * cos(q) * sin((m - l) / 2) ** 2))
rtt = lambda d: 18 + d * 1.6 / 100          # there and back: light in glass 200 km per ms, cables take detours (×1.6), 18 ms for the mobile network
def engaged(load, lines):          # Erlang B: share of the calls that find no free line
    b = 1.
    for i in range(1, lines + 1): b = load * b / (i + load * b)
    return b
def lines_for(load, limit=.001): n = int(load); n = next(i for i in range(n, 10 * n + 50) if engaged(load, i) < limit); return n
if __name__ == "__main__":
    print("there and back in ms | " + " | ".join(f"{s:>9}" for s in SITE)); [print(f"{c:20} | " + " | ".join(f"{rtt(km(p, q)):9.0f}" for q in SITE.values())) for c, p in CITY.items()]
    far, near = rtt(km(CITY["Delhi"], SITE["Virginia"])), rtt(km(CITY["Delhi"], SITE["Mumbai"])); inner = km(SITE["Mumbai"], SITE["Virginia"]) * 1.6 / 100; print(f"\nper turn, everything in Mumbai: {near:.0f} ms. Everything in Virginia: {far:.0f}. Sound in Mumbai, but listen, think and speak each called separately in Virginia: {near + 3 * inner:.0f}")
    day, minutes, peak = 40_000, 4, .12; load = day * peak * minutes / 60; n = lines_for(load); print(f"\n{day:,} calls a day of {minutes} min, {peak:.0%} of them in the busiest hour → {load:.0f} at once on average; so that only 1 in 1,000 hears “engaged”: {n} lines")
    for name, share in {"two sites, 60 : 40": (.6, .4), "each one can carry everything": (1, 1)}.items(): print(f"   {name:30}: {' + '.join(str(lines_for(load * s)) for s in share)} = {sum(lines_for(load * s) for s in share)} lines")
