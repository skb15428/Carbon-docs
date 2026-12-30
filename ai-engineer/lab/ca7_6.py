# Purpose: when should the machine hand over to a person? Too early costs people, too late costs customers. We play 40,000 calls with different rules and count: solved, hung up in anger, ₹ per solved call.
import random
def calls(after, sense=True, summary=True, n=40_000, seed=3):          # after: hand over after so many misunderstandings in a row
    r = random.Random(seed); solved = angry = 0; rupees = 0.
    for _ in range(n):
        hard = r.random() < .22; noisy = r.random() < .15; miss = .45 if noisy else .12; minutes = bad = 0; person = False
        if sense and hard and r.random() < .8: person = True; minutes = .7          # recognised in the first sentence: complaint, death, injury, wants a person
        turns = 0
        while not person:
            minutes += .5; turns += 1
            if r.random() < miss: bad += 1
            else:
                bad = 0
                if turns >= 5 and not hard: solved += 1; break
            if hard and turns >= 6: bad += 1
            if bad >= after: person = True; break
            if bad >= 2 and r.random() < .30 * (bad - 1): angry += 1; break
        rupees += minutes * 3.9
        if person:
            if r.random() < (.03 if summary else .09): angry += 1
            else: solved += 1
            rupees += (5.0 if summary else 6.5) * 5          # a person: ₹300 an hour, ₹5 a minute; without a summary he has to ask everything again
    return solved / n, angry / n, rupees / solved
if __name__ == "__main__":
    print("rule                                             | solved | hung up in anger | ₹ per solved call")
    for n, a in {"never hand over": (99, False), "after 4 misunderstandings": (4, False), "after 2": (2, False), "after 1": (1, False), "after 2, hard cases at once": (2, True), "after 2, hard at once, but without a summary": (2, True, False)}.items(): s, g, c = calls(*a); print(f"{n:48} | {s:6.1%} | {g:16.1%} | {c:.1f}")
    print("\nand if a part fails: listening dead → second provider → “please type” by message; thinking dead → fixed menu; speaking dead → simple computer voice; everything dead → straight to a person")
