# Purpose: “it depends, because…” with a number. For a decision (API or own GPUs) we ask for every assumption: how far may it be off before I'd decide differently? The one that flips soonest is the one to find out about.
from a161_3 import DAY, HOURS, cards
BASE = dict(day=50_000, api=.21, card=198, speed=7.4, care=12); NAME = {"day": "questions a day", "api": "₹ per question at the API", "card": "₹ per card and hour", "speed": "questions a second per server", "care": "days a month to look after it"}
def api(x): return 60 * DAY / 24 + 5 * DAY + x["day"] * 30 * x["api"]
def own(x): return 95 * DAY / 24 + x["care"] * DAY + cards(x["day"], x["speed"]) * x["card"] * HOURS
better = lambda x: "API" if api(x) <= own(x) else "own cards"
def flip(k):          # nearest factor, up or down, at which the choice changes
    for i in range(1, 2000):
        for f in (1 + i * .01, 1 / (1 + i * .01)):
            if better({**BASE, k: BASE[k] * f}) != better(BASE): return f
if __name__ == "__main__":
    print(f"50,000 questions a day: API ₹{api(BASE) / 1e5:.1f} lakh, own cards ₹{own(BASE) / 1e5:.1f} lakh a month → {better(BASE)}\n\nthe choice changes if …"); R = sorted(((max(f, 1 / f) if f else 99), k, f) for k in NAME for f in [flip(k)])
    [print(f"   {NAME[k]:30} " + (f"is {f:.2f} × as large ({BASE[k] * f:,.2f} instead of {BASE[k]:,})" if f else "never, whatever it is")) for _, k, f in R]
    print(f"\nthe sentence: “At 50,000 a day I'd take the API: ₹{api(BASE) / 1e5:.1f} against {own(BASE) / 1e5:.1f} lakh. It depends mainly on the volume and the price per question. From about {BASE['day'] * flip('day'):,.0f} a day on I'd do the sums again.”")
