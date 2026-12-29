# Purpose: guards take time. One after the other, side by side with the answer, or piece by piece while it's being written? A calculation of when the customer sees the first word, and of what he's already seen when the guard says stop.
FIRST, PER = .45, .012          # the model: seconds to the first word, per word after that
IN = {"rules": .001, "classifier": .012, "judge (small model)": .18}; OUT = {"rules": .001, "classifier": .012, "judge (small model)": .25}
def behind(words=150): a = sum(IN.values()); return a + FIRST + words * PER + sum(OUT.values()), a + FIRST + words * PER + sum(OUT.values())          # first word visible, finished
def beside(words=150): s = max(sum(IN.values()), FIRST); return s + words * PER + sum(OUT.values()), s + words * PER + sum(OUT.values())
def pieces(words=150, k=25, late=0): s = max(sum(IN.values()), FIRST); c = OUT["rules"] + OUT["classifier"]; return s + k * PER + c, s + words * PER + c          # only after each checked piece is it shown
if __name__ == "__main__":
    print("answer with 150 words                                | first word visible | finished"); [print(f"{n:52} | {a:16.2f} s | {b:.2f} s") for n, (a, b) in (("no guard at all", (FIRST, FIRST + 150 * PER)), ("everything one after the other", behind()), ("entrance beside the model, exit at the end", beside()), ("entrance beside it, exit in pieces of 25 words", pieces()), ("the same, pieces of 60 words", pieces(k=60)))]
    print("\nstop after the 80th word: what has the customer seen?\n   checked at the end, but shown at once: 80 words; pieces of 25: 75 words of which all were checked; everything held back: nothing")
    n = 100_000; print(f"\n{n:,} answers a day: rules ₹0; classifier on the processor ₹{n * .024 / 3600 * 12:,.0f}; judge for all ₹{n * 2 * (260 * 9 + 2 * 45) / 1e6:,.0f}; judge only for the 8% that are unsure ₹{n * .08 * 2 * (260 * 9 + 2 * 45) / 1e6:,.0f}")
