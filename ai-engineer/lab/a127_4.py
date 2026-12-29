# Purpose: what a fine-tuned model really costs. Not the ₹500 for the graphics card, but the data, the evals and the upkeep for two years. From how many tickets a month on does it pay?
from a127_2 import ticket
HOUR = 1500          # ₹ per hour of an engineer
ONCE = {"collect and check 1,500 examples": 60 * HOUR, "build the evals": 30 * HOUR, "training runs, trying settings": 25 * HOUR, "graphics card for all the runs": 8000, "server, rollout, way back": 25 * HOUR}
YEAR = {"retrain every quarter (new products, new words)": 4 * 16 * HOUR, "move to a new base model once a year": 40 * HOUR, "check samples every week": 52 * 1 * HOUR, "graphics cards for that": 12000}
def total(n, months=24): p, t = ticket("large", 2000)[0], ticket("small", 0)[0]; return p * n * months, sum(ONCE.values()) + sum(YEAR.values()) * months / 12 + t * n * months
if __name__ == "__main__":
    for title, D in (("once", ONCE), ("every year", YEAR)): print(f"{title}: ₹{sum(D.values()):,}"); [print(f"   {k:48} {v:9,}") for k, v in D.items()]
    print(f"\nthe graphics card's share of the first bill: {ONCE['graphics card for all the runs'] / sum(ONCE.values()):.0%}\n\ntickets a month | prompt, 2 years | fine-tuned, 2 years | cheaper")
    for n in (20_000, 200_000, 1_000_000, 5_000_000): a, b = total(n); print(f"{n:15,} | {a:15,.0f} | {b:19,.0f} | {'prompt' if a < b else 'fine-tuned'}")
    d = ticket("large", 2000)[0] - ticket("small", 0)[0]; print(f"\nturning point: {(sum(ONCE.values()) + 2 * sum(YEAR.values())) / 24 / d:,.0f} tickets a month")
