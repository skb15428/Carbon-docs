# Purpose: may the assistant send mails itself? Not “yes” or “no” but: which ones? Four rules on 10,000 mails, with the costs of asking (15 seconds of attention), of a wrong mail, and of the trick of waiting 60 seconds before it really goes out.
import random
KIND = {"“thanks, got it”": (.35, .01, 5, 1), "confirm a date": (.30, .04, 60, 1), "answer to a customer": (.20, .06, 800, 1), "to somebody new": (.08, .08, 3_000, 0), "to more than 20 people": (.03, .05, 20_000, 0), "with money or a contract": (.04, .07, 60_000, 0)}          # share, how often wrong, ₹ damage, can it be put right by a second mail?
def cost(rule, n=10_000, seed=0):
    r = random.Random(seed); money = secs = asked = wrong = 0
    for _ in range(n):
        k = r.choices(list(KIND), [v[0] for v in KIND.values()])[0]; _, p, harm, soft = KIND[k]; bad = r.random() < p; how = rule(k)
        if how == "ask": asked += 1; secs += 15; caught = r.random() < (.55 if rule is ASK_ALL else .92)          # whoever's asked 10,000 times no longer reads
        elif how == "wait": secs += 1; caught = r.random() < .35          # the notice “goes out in 60 s” is glanced at
        else: caught = False
        if bad and not caught: money += harm; wrong += 1
    return asked, wrong, money, secs * 300 / 3600
ASK_ALL = lambda k: "ask"
RULES = {"sends everything itself": lambda k: "go", "asks every time": ASK_ALL, "asks for new, many, money; else at once": lambda k: "go" if KIND[k][3] else "ask", "+ others go out after 60 seconds": lambda k: ("go" if KIND[k][2] < 10 else "wait") if KIND[k][3] else "ask"}
if __name__ == "__main__":
    print("rule                                      | asked | wrong ones sent | ₹ damage  | ₹ attention | together"); [print(f"{n:41} | {a:5,} | {w:15,} | {m:9,.0f} | {s:11,.0f} | {m + s:,.0f}") for n, f in RULES.items() for a, w, m, s in [cost(f)]]
