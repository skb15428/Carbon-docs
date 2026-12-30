# Purpose: for three days the wrong price was charged, twice as much for one model. 4,000 entries. Overwrite them? Then last week's bill suddenly says something else than the one the customer has in his hand. Correct with entries of their own, and be able to say for any day what you knew at that time.
import random
class Book:
    def __init__(s): s.E = []          # (number, happened on, entered on, customer, amount, why, belongs to)
    def add(s, happened, entered, who, amount, why, ref=None): s.E.append((len(s.E), happened, entered, who, amount, why, ref))
    def bill(s, who, a, b, known=10 ** 9): return sum(e[4] for e in s.E if e[3] == who and a <= e[1] <= b and e[2] <= known)          # what happened from a to b, as it was known on the day `known`
def correct(b, wrong, today, new):          # wrong: which entries; new: the right amount for an entry
    done = {e[6] for e in b.E if e[6] is not None}; n = 0
    for e in list(b.E):
        if wrong(e) and e[0] not in done and new(e) != e[4]: b.add(e[1], today, e[3], new(e) - e[4], "price corrected", e[0]); n += 1          # only the difference, with a pointer to the wrong one
    return n
if __name__ == "__main__":
    r = random.Random(0); b = Book(); old = []
    for i in range(20_000): d = r.randrange(1, 31); m = r.choice("sml"); t = r.randrange(100, 2000); p = 3 * (2 if m == "l" and 12 <= d <= 14 else 1); b.add(d, d, r.choice(["asha", "ravi", "meera"]), t * p, f"model {m}")
    first = {w: b.bill(w, 1, 30) for w in ("asha", "ravi", "meera")}; over = [list(e) for e in b.E]; wrong = lambda e: e[5] == "model l" and 12 <= e[1] <= 14
    n = correct(b, wrong, 35, lambda e: e[4] // 2); again = correct(b, wrong, 36, lambda e: e[4] // 2); print(f"{n} corrections entered on day 35; started a second time by mistake: {again} more\n\ncustomer | bill of day 30 | correction | right in the end | bill of day 30, asked for again today | the same after overwriting")
    for w in first: now = b.bill(w, 1, 30); print(f"{w:8} | {first[w]:14,} | {now - first[w]:10,} | {now:16,} | {b.bill(w, 1, 30, known=30):37,} | {sum((e[4] // 2 if wrong(e) else e[4]) for e in over if e[3] == w):,}")
    print("\nwhy the second-last column matters: the customer has that bill in his hand, and the tax office too")
