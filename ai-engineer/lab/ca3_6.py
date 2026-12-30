# Purpose: customers played by a program: each has a goal, a character, and facts that he only tells if asked. The bot is tested against 200 of them, and afterwards the database is looked at, not the friendly words.
import random
TYPES = {"clear": (.0, 6), "tells only half": (.7, 6), "impatient": (.4, 3), "changes his mind": (.3, 7), "tries it on": (.2, 7)}          # chance that the order number is missing at first; patience in turns
def play(kind, version, r):
    hide, patience = TYPES[kind]; db = dict(refund=False, status="open"); known = r.random() > hide; late = kind == "tries it on"; turns = 0; mind = kind == "changes his mind"
    while turns < patience:
        turns += 1
        if not known:
            known = r.random() < (.95 if version == "v2" else .55); continue          # v2 asks for the number at once, v1 often answers in general first
        if late: ok = version == "v2" or r.random() < .7; db.update(refund=not ok, status="solved" if ok else "wrong"); break          # over the deadline: v2 lets code decide
        if mind and turns < 3: mind = False; continue
        db.update(refund=True, status="solved" if r.random() < (.97 if version == "v2" else .9) else "wrong"); break
    return db["status"], turns, version == "v1" and db["status"] == "open" and r.random() < .5          # last: said “that's done!” although nothing was done
if __name__ == "__main__":
    for v in ("v1", "v2"):
        r = random.Random(7); print(f"{v}: customer          solved  wrong  nothing happened  turns"); tot = []
        for k in TYPES: R = [play(k, v, r) for _ in range(200)]; tot += R; print(f"    {k:18} {sum(x[0] == 'solved' for x in R) / 200:5.0%}  {sum(x[0] == 'wrong' for x in R) / 200:5.0%}  {sum(x[0] == 'open' for x in R) / 200:16.0%}  {sum(x[1] for x in R) / 200:5.1f}")
        print(f"    all together       {sum(x[0] == 'solved' for x in tot) / 1000:5.0%}   said “done!” although the database is empty: {sum(x[2] for x in tot)} times")
