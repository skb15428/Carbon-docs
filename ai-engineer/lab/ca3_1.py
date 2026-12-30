# Purpose: which number should the support bot chase? Three bots, 10,000 conversations each. “Not passed on to a person” looks best for the worst one. Solved means: not asked again within 7 days, and right.
BOTS = {"A: hides the way to a person": dict(passed=.12, solved=.41, back=.38, angry=.09), "B: passes on when unsure": dict(passed=.34, solved=.61, back=.04, angry=.01), "C: passes everything on quickly": dict(passed=.72, solved=.27, back=.01, angry=.005)}          # shares of all; the rest: gave up quietly
PERSON, BOT, BACK, LOST = 90, 4, 110, 1800          # ₹: a person solves it (18 min), a conversation with the bot, somebody comes back annoyed, a customer who leaves
def cost(b): return b["passed"] * (PERSON + BOT) + b["solved"] * BOT + b["back"] * (BOT + BACK) + b["angry"] * LOST
if __name__ == "__main__":
    print("bot                              | “contained” | really solved | back within 7 days | ₹ per conversation"); [print(f"{n:32} | {1 - b['passed']:11.0%} | {b['solved']:13.0%} | {b['back']:18.0%} | {cost(b):.0f}") for n, b in BOTS.items()]; print(f"{'all by people':32} | {'–':>11} | {'–':>13} | {'2%':>18} | {PERSON}")
    print("\nand by kind, B: " + ", ".join(f"{k} {v:.0%}" for k, v in {"where's my parcel": .86, "how do returns work": .81, "change an order": .58, "money back": .44, "it's broken": .37, "complaint": .06}.items()))
