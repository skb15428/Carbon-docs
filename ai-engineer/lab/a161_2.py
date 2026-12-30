# Purpose: prompt, look up or fine-tune? Eight cases from real life and three questions that decide almost everything: is knowledge missing or behaviour? How much is it and how often does it change? How many calls are there to share the cost?
CASES = [("answer from 12 pages of house rules", "knowledge", 12, 1, 2_000), ("answer from 40,000 pages, daily new", "knowledge", 40_000, 900, 5_000), ("always our tone, 3 sentences", "behaviour", 0, 0, 300), ("sort 9 lakh mails a day into 40 drawers", "behaviour", 0, 1, 900_000), ("sums from the sales database", "live data", 0, 0, 400), ("doctor's letters with our abbreviations", "both", 3_000, 20, 60_000), ("who may see which contract", "knowledge", 9_000, 60, 1_000), ("write code in our own language", "both", 500, 2, 80_000)]          # name, what's missing, pages, changes a month, calls a day
def choose(lack, pages, changes, day):
    out = [] if lack != "live data" else ["tool / SQL"]
    if lack in ("knowledge", "both"): out.append("all in the prompt, cached" if pages <= 50 else "look up (RAG)")
    if lack in ("behaviour", "both"): out.append("fine-tune a small model" if day >= 50_000 else "prompt + examples")
    return out
if __name__ == "__main__":
    for n, *x in CASES: print(f"{n:41} missing: {x[0]:10} → {' + '.join(choose(*x))}")
    ft = sum("fine-tune" in " ".join(choose(*x)) for _, *x in CASES); print(f"\nfine-tuning in {ft} of {len(CASES)}, always because of behaviour and many calls, never to teach facts"); per = lambda model, extra: model + extra; print(f"when does it pay? A training incl. data ₹1.5 lakh; per call the large model ₹0.21, a small trained one ₹0.02: after {150_000 / (.21 - .02) / 1e5:.1f} lakh calls. At 300 a day that's {150_000 / .19 / 300 / 365:.0f} years, at 9 lakh a day {150_000 / .19 / 900_000 * 24:.0f} hours")
