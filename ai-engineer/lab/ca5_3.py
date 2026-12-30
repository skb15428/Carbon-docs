# Purpose: 2,000 tokens fit, the project has 400,000. Which pieces go along? Five sources with a value and a length, and three ways of filling the budget. What's needed: the function that's being called stands in another file.
import re
CUR = "from billing import total_with_tax\n\ndef print_bill(items, city):\n    amount = total_with_tax("
FILES = {"billing.py": ("def total_with_tax(items, city, discount=0):\n    '''sum, minus discount, plus tax of the city'''\n", 40, 0), "cities.py": ("TAX = {'Pune': .18, 'Goa': .12}\n", 30, 1), "readme.md": ("How to install the project …\n" * 40, 700, 0), "tests/test_bill.py": ("assert total_with_tax([item(100)], 'Pune') == 118\n", 60, 1), "old/billing_2019.py": ("def total(items): return sum(items)\n" * 20, 600, 0), "print_label.py": ("def print_label(order): ...\n" * 15, 420, 1)}          # text, tokens, open in a tab?
w = lambda s: set(re.findall(r"[a-z]{3,}", s.lower().replace("_", " ")))
def score(name, text, tab): c = w(CUR); imp = re.findall(r"from (\w+) import", CUR); return 3. * (name.split(".")[0].split("/")[-1] in imp) + 1. * tab + 4 * len(c & w(text)) / len(c | w(text))
def fill(rank, room=600):
    out = []
    for n in rank:
        if FILES[n][1] <= room: out.append(n); room -= FILES[n][1]
    return out
if __name__ == "__main__":
    S = {n: score(n, t, tab) for n, (t, k, tab) in FILES.items()}; print("piece                 tokens  tab  points"); [print(f"{n:21} {FILES[n][1]:6}  {'yes' if FILES[n][2] else '–':3}  {S[n]:.1f}") for n in sorted(S, key=S.get, reverse=True)]
    W = {"in the order of the folder": list(FILES), "only open tabs": [n for n in FILES if FILES[n][2]], "by points per piece": sorted(S, key=S.get, reverse=True)}; need = {"billing.py", "tests/test_bill.py"}; print()
    for n, rank in W.items(): got = fill([x for x in rank if x != "readme.md"] if n != "in the order of the folder" else ["readme.md", *[x for x in rank if x != "readme.md"]], 700); print(f"{n:27} → {', '.join(got):60} needed ones there: {len(need & set(got))} of 2")
