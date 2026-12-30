# Purpose: buy it ready-made, build on an API, or run the model yourself? Four curves with a fixed and a variable part. They cross, and the crossing points are the answer to “it depends”.
from math import ceil
DAY, HOURS = 12_000, 730          # ₹ per engineer's day; hours a month
def buy(d): return 40_000 + d * 30 * 1.6                                                     # licence + ₹ per question
def build(d, api=.21): return 60 * DAY / 24 + 5 * DAY + d * 30 * api                        # 60 days of work spread over 2 years, 5 days a month to look after it
def cards(d, speed): return 2 * (ceil(d / 86400 * 4 / speed) + 1)                            # servers of 2 cards for the peak, plus one spare
def own(d, card=359, speed=3.7, care=9): return 95 * DAY / 24 + care * DAY + cards(d, speed) * card * HOURS          # by the hour, 3.7 questions a second per server (topic 105)
def tuned(d): return own(d, 198, 7.4, 12)                                                    # reserved for a year ($2.20) and the server made twice as fast, 3 days more care
WAYS = {"buy": buy, "build on an API": build, "own cards by the hour": own, "own cards, tuned": tuned}
cross = lambda f, g, step=1000, top=5 * 10**6: next((d for d in range(step, top, step) if f(d) < g(d)), None)
if __name__ == "__main__":
    print("questions a day | ₹ lakh a month: " + " | ".join(WAYS) + " | cheapest"); [print(f"{d:15,} | " + " | ".join(f"{f(d) / 1e5:7.1f}" for f in WAYS.values()) + f" | {min(WAYS, key=lambda w: WAYS[w](d))}") for d in (300, 1_000, 3_000, 20_000, 100_000, 300_000, 1_000_000)]
    print(f"\nbuilding beats buying from {cross(build, buy, 10):,} a day on"); print("own cards by the hour beat the API:", cross(own, build) or "never, however many questions"); print(f"own cards, tuned: from {cross(tuned, build):,} a day on"); print("and if a small model for ₹0.05 is good enough at the provider:", cross(tuned, lambda d: build(d, .05)) or "never")
