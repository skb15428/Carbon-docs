# Purpose: the rollout as a table that a program can carry out: who gets it, for how long, what stops it. And beforehand the sum: how much harm can each step do at most until somebody notices?
STEPS = [("our own people", 40, 5, 1), ("1% of the customers", 200, 4, 1), ("10%", 2_000, 5, .5), ("50%", 10_000, 7, .25), ("everybody", 20_000, 0, .25)]          # who, questions a day, days, days until a fault is noticed
STOP = {"wrong information": .02, "gave up": .15, "₹ per question": 1.5}
def worst(q, late, bad=.33, harm=150): return q * late * bad * harm          # a third of the answers wrong, ₹150 each, until it's noticed
def go(step, seen): over = [f"{k} {v} > {STOP[k]}" for k, v in seen.items() if v > STOP[k]]; return ("back to the last step: " + ", ".join(over)) if over else "next step"
if __name__ == "__main__":
    print("step                 | questions a day | days | harm at most until it's noticed"); [print(f"{n:20} | {q:15,} | {d or '–':>4} | ₹{worst(q, l):9,.0f}") for n, q, d, l in STEPS]
    print(f"\nall at once, noticed after a day: ₹{worst(20_000, 1):,.0f}\n\n10%, day 2:", go(2, {"wrong information": .008, "gave up": .09, "₹ per question": .6})); print("50%, day 1:", go(3, {"wrong information": .031, "gave up": .11, "₹ per question": .7})); print("\nway back: a switch, one second, tried out on day 3 (topic 148)")
