# Purpose: an error comes back. Try again, switch to another provider, or tell the program? 100,000 calls with the errors that really occur. A gateway that switches at every error against one that looks at what kind it is.
import random
KINDS = {          # share of the calls, does the same thing help again?, does another provider help?, already paid for?
    "fine": (.955, 0, 0, 1), "503 overloaded": (.012, .5, .99, 0), "429 our limit's used up": (.010, .1, .97, 0), "timeout after half the answer": (.004, .6, .98, 1), "400 question's wrong": (.009, 0, 0, 0), "413 question's too long": (.004, 0, .3, 0), "401 our key's invalid": (.001, 0, .99, 0), "refused: forbidden content": (.005, 0, .25, 1)}
WISE = {"503 overloaded": "again, then switch", "429 our limit's used up": "switch", "timeout after half the answer": "switch, mark the first as paid", "400 question's wrong": "tell", "413 question's too long": "switch to one with more room", "401 our key's invalid": "switch, alarm", "refused: forbidden content": "tell"}
def run(way, n=100_000, seed=0, price=.32):
    r = random.Random(seed); o = dict(answered=0, useless=0, paid=0., around=0, late=0); names, w = list(KINDS), [v[0] for v in KINDS.values()]
    for k in r.choices(names, w, k=n):
        _, again, other, paid = KINDS[k]; o["paid"] += paid; ok = k == "fine"; tries = 1
        if ok: o["answered"] += 1; continue
        if way == "none": continue
        plan = ["again", "again", "other", "other"] if way == "every error" else {"again, then switch": ["again", "other"], "tell": []}.get(WISE[k], ["other"])
        for p in plan:
            tries += 1; good = r.random() < (again if p == "again" else other); o["paid"] += good or paid
            if not good: o["useless"] += 1
            if good:
                if k.startswith("refused"): o["around"] += 1          # the second provider answers what the first one refused for a good reason
                else: o["answered"] += 1
                break
        o["late"] += tries > 3
    return {**o, "paid": o["paid"] * price}
if __name__ == "__main__":
    print("100,000 calls, 4.5% with an error\n\ngateway                     | answered | attempts for nothing | four attempts and more | forbidden things got through | paid")
    for n, k in (("passes every error on", "none"), ("again or switch, every error", "every error"), ("looks at the kind", "wise")): o = run(k); print(f"{n:28}| {o['answered'] / 1000:7.2f}% | {o['useless']:20,} | {o['late']:22,} | {o['around']:28} | ₹{o['paid']:,.0f}")
    print("\nwhat the third one does:"); [print(f"   {k:30} → {v}") for k, v in WISE.items()]
