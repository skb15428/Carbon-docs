# Purpose: 4,096 graphics cards, one job, and all of them have to be finished before anybody may go on. What does that mean if one card breaks every five years on average, and one is always a bit slower? What's left of 24 hours?
import math, random
YEARS = 5.          # a single card (with its cable, memory, share of the server) lives this long until it fails
def failures(n): return YEARS * 365 * 24 / n          # hours until SOME card fails
def slowest(n, spread=.02, seed=0): r = random.Random(seed); return sum(max(r.gauss(1, spread) for _ in range(min(n, 4096))) for _ in range(60)) / 60
def useful(n, notice, fetch, every, save, days=60, seed=0):          # hours: notice = until the failure's noticed, fetch = until it's running again, every = between two saved states, save = how long saving stops everybody
    r = random.Random(seed); t = good = 0.; T = days * 24
    while t < T:
        f = r.expovariate(1 / failures(n)); k = int(f // (every + save)); done = k * every; good += done; t += f + notice + fetch          # whatever's been calculated since the last saved state is lost
    return good / t
if __name__ == "__main__":
    print("cards  | something breaks every | the slowest one in a round | useful time: by hand | quickly, by itself")
    for n in (8, 256, 1024, 4096, 16384): f = failures(n); print(f"{n:6,} | {f:14,.1f} hours   | {slowest(n) - 1:+26.1%} | {useful(n, .4, .8, 3., .1):20.0%} | {useful(n, .02, .08, .5, .003):.0%}")
    n = 4096; print(f"\nper day with {n:,} cards: {24 / failures(n):.1f} failures. Llama 3 (2024, 16,384 cards) had 419 unexpected ones in 54 days, that's {419 / 54:.1f} a day; this calculation says {24 / failures(16384):.1f}")
    c = n * 198; print(f"one hour of the cluster at ₹198 a card: ₹{c:,}; one minute in which 4,095 wait for one: ₹{c / 60:,.0f}")
