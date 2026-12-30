# Purpose: twelve people have to agree, and you're nobody's boss. Do you write a mail to all of them, or talk to three first? Who listens to whom is a net. We try out all groups of three and count how many are convinced in the end.
from itertools import combinations
HEARS = {"Asha": ["Ravi", "Meera"], "Ravi": ["Meera", "Imran"], "Meera": ["Imran"], "Imran": ["Meera", "Devika"], "Leela": ["Asha", "Ravi"], "Omar": ["Devika", "Imran"], "Devika": ["Sunil"], "Sunil": ["Devika", "Tara"], "Tara": ["Sunil", "Meera", "Imran"], "Kabir": ["Leela", "Asha"], "Nina": ["Tara", "Omar", "Sunil"], "Zoya": ["Omar", "Nina"]}          # on whose opinion each one relies
def spread(first):          # somebody comes along if at least half of those he listens to are for it
    yes = set(first)
    while True:
        new = {p for p, h in HEARS.items() if p not in yes and sum(x in yes for x in h) * 2 >= len(h)}
        if not new: return yes
        yes |= new
if __name__ == "__main__":
    heard = {p: sum(p in h for h in HEARS.values()) for p in HEARS}; print("listened to by:", ", ".join(f"{p} {k}" for p, k in sorted(heard.items(), key=lambda t: -t[1])))
    print("\nwhom you talk to first                 | for it in the end"); own = ("Kabir", "Zoya", "Leela"); best = {k: max(combinations(HEARS, k), key=lambda c: len(spread(c))) for k in (1, 2)}
    for n, c in (("mail to all, nobody in particular", ()), ("the three who sit next to you", own), ("the one with most listeners", (max(heard, key=heard.get),)), ("the best two", best[2])): print(f"{n:38} | {len(spread(c)) if c else 0:2} of 12   {', '.join(c)}")
    print("\nand with them you don't talk about your idea but about theirs: what would have to be true for you to be for it? Their answer goes into the doc, with their name")
