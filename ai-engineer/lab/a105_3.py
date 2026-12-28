# Purpose: what does a million tokens cost on your own cards, and from when on is that cheaper than an interface? Fixed costs per hour against a price per token: everything hangs on how full the cards are.
import math
def own(usd_hour, cards, tps, load, rupee=90, extra=1.25): return usd_hour * cards * rupee * extra / (tps * load * 3600) * 1e6          # load: average use ÷ maximum; extra: network, storage, people on call
def mix(inp, out, price_in, price_out): return (inp * price_in + out * price_out) / 1e6
def day(n, usd=3.99, server=3.7, peak=3.75, cards=2): k = max(2, math.ceil(n / 86400 * peak / server) + 1); return k, k * cards * usd * 90 * 1.25 * 24          # servers for the peak + 1 spare, price per day
def even(price, **k):          # from how many questions a day on is it always cheaper than the interface? (None: never)
    N = range(5_000, 10_000_001, 5_000); bad = [n for n in N if day(n, **k)[1] >= n * price]; return None if not bad or bad[-1] == N[-1] else bad[-1] + 5000
if __name__ == "__main__":
    print("70B model on 2 × H100 at $3.99, 1,000 tokens/s written in time\naverage load | ₹ per million tokens written"); [print(f"{l:12.0%} | {own(3.99, 2, 1000, l):.0f}") for l in (.05, .10, .25, .40, .70)]
    q, p = mix(1100, 270, 80, 400), mix(1100, 270, 15, 60); print(f"\none question (1,100 in, 270 out) through an interface: ₹{q:.3f} with a strong model, ₹{p:.3f} with an open 70B model from a provider (₹15/₹60 per million, assumed)\n\nquestions a day | strong model | open model from a provider | own servers")
    for n in (10_000, 50_000, 200_000, 500_000, 1_500_000): k, c = day(n); print(f"{n:15,} | ₹{n * q:11,.0f} | ₹{n * p:25,.0f} | {k:2} servers, ₹{c:10,.0f}")
    print("\nown servers, per question with very many questions, and from how many a day on they’re cheaper than the strong model / the provider")
    for n, k in (("by the hour, $3.99", {}), ("reserved for a year, $2.20", dict(usd=2.2)), ("reserved, night jobs fill the valley (peak 2 instead of 3.75)", dict(usd=2.2, peak=2.)), ("the same, a server that manages twice as much", dict(usd=2.2, peak=2., server=7.4))): f = lambda x: f"{x:,}" if x else "never"; print(f"  {n:62} ₹{day(10_000_000, **k)[1] / 1e7:.3f}   {f(even(q, **k)):>8} / {f(even(p, **k))}")
