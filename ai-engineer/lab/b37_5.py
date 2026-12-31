# Purpose: the exercise. A preparation plan from your own self-ratings: for a target kind of company, rank its rounds by how weak you are at them, then list the book's modules and first pages to work through for each, weakest first.
from bookdata import load
from b37_1 import LOOPS, PREP, match
RATE = {"screen": 4, "coding": 3, "AI-assisted coding": 2, "ML depth": 3, "system design": 2, "project deep dive": 3, "values": 4, "case study": 1}   # 1 = weak, 5 = strong: an example; put your own
T = load()
for target in ("AI lab", "Forward-deployed"):
    order = sorted(LOOPS[target], key=lambda r: (RATE[r], r)); print(f"{target}: rounds weakest first → " + ", ".join(f"{r} ({RATE[r]})" for r in order))
    for r in order[:3]:
        mods = list(dict.fromkeys((t["module"], t["mtitle"]) for p in PREP[r] for t in T if match(t, p)))
        pages = list({t["n"]: t for p in PREP[r] for t in T if match(t, p) and t["page"]}.values())          # in the order the plan lists the modules
        print(f"  {r}: {len(mods)} modules, {len(pages)} pages; start with " + "; ".join(f"{t['n']} {t['t']}" for t in pages[:3]))
    print()
print("redo the ratings after each mock interview (B42), and the plan changes with them")
