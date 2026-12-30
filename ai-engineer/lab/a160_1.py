# Purpose: the first five minutes of a design interview: what does a wrong answer cost? From two numbers follows how good the AI has to be before it may answer alone, and with that the whole drawing: alone, asking back, or only a draft.
SAVES = 30          # ₹ per question that no person has to answer (6 minutes at ₹300 an hour)
ASKS = [("where is my parcel?", 9000, 40, .94), ("can I send this back?", 5000, 300, .92), ("is this pan safe on induction?", 3500, 800, .94), ("please refund ₹2,000", 2000, 2000, .96), ("the kettle burnt my hand", 500, 50_000, .90)]          # a day; ₹ per wrong answer; right today
def needed(wrong): return wrong / (wrong + SAVES)          # below this share of right ones answering alone loses money
def role(wrong, right): return "alone" if right > needed(wrong) else "a person looks at the draft" if wrong < 10_000 else "straight to a person"
if __name__ == "__main__":
    print("question                        | a day | a wrong one | has to be right | is today | so"); [print(f"{q:31} | {n:5,} | ₹{w:9,} | {needed(w):14.1%} | {r:7.0%} | {role(w, r)}") for q, n, w, r in ASKS]
    n = sum(a[1] for a in ASKS); alone = sum(a[1] for a in ASKS if role(a[2], a[3]) == "alone"); print(f"\n{n:,} questions a day, {alone / n:.0%} may be answered alone. One bot for everything at 93% would cost ₹{sum(a[1] * a[2] * .07 for a in ASKS) / 1e5:.1f} lakh a day in mistakes; it saves ₹{n * SAVES / 1e5:.0f} lakh")
