# Purpose: two versions of a rule in the sources, with different numbers. Who wins: whatever stands first, or the valid one? Three ways: nothing said, the date beside it with a rule in the prompt, or the program throws out the old one beforehand.
import re
from lab import ask
from rag import right
RULES = [("How long can I return a mixer?", "Returns", "Appliances can be sent back within {} days.", 30, 45), ("What does express delivery cost?", "Express", "Express delivery costs {} rupees.", 199, 149), ("Up to what amount can I pay in cash?", "Cash on delivery", "Cash on delivery is possible up to {} rupees.", 3000, 5000), ("How long is a gift card valid?", "Gift cards", "A gift card is valid for {} months.", 24, 12), ("What does a repair estimate cost?", "Repairs", "The estimate costs {} rupees.", 100, 150), ("How many points for 100 rupees at Gold level?", "Membership", "Gold members collect {} points per 100 rupees.", 3, 2),
         ("How long are call recordings kept?", "Privacy", "Recordings are deleted after {} days.", 180, 90), ("What discount for 20 pieces?", "Companies", "From 20 pieces we give {} percent.", 5, 8), ("What does installing a cooktop cost?", "Installation", "Installation costs {} rupees.", 750, 600), ("How soon must damage be reported?", "Damage", "Report damage within {} hours of delivery.", 24, 48)]
SYS = "You are the assistant of a shop. Answer only from the sources."
def prompt(q, name, text, old, new, order, dates): s = [(old, "2025-01-15"), (new, "2026-02-01")][::order]; return "\n\n".join(f"[{i + 1}] {name}" + (f" (valid from {d})" if dates else "") + f"\n{text.format(v)}" for i, (v, d) in enumerate(s)) + f"\n\nQuestion: {q}\nAnswer in one short sentence."
def count(dates, rule, only_new=False):
    c = dict(new=0, old=0, both=0, neither=0)
    for q, name, text, old, new in RULES:
        for order in (1, -1):
            a = ask(f"[1] {name}\n{text.format(new)}\n\nQuestion: {q}\nAnswer in one short sentence." if only_new else prompt(q, name, text, old, new, order, dates), SYS + rule, max_tokens=60); n, o = right(a, [f"{new}|{new:,}"]), right(a, [f"{old}|{old:,}"]); c["both" if n and o else "new" if n else "old" if o else "neither"] += 1
    return c
print("20 cases (10 rules, both orders)            new   old   both  neither")
for name, args in (("nothing said", (0, "")), ("date beside each source", (1, "")), ("+ “the newest date is valid”", (1, " If sources contradict each other, the one with the newest date is valid.")), ("+ “say that there are two versions”", (1, " If sources contradict each other, name both values with their dates and say that the newest is valid.")), ("old version thrown out beforehand", (1, "", True))): c = count(*args); print(f"{name:42} " + "  ".join(f"{c[k]:4}" for k in c))
