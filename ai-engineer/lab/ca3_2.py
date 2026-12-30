# Purpose: a question needs two things: the rule (from the handbook) and the case (from the order system). Neither alone is enough. And the decision itself is made by code, not by the model: the model asks and explains.
from datetime import date
RULES = {"returns": dict(days=30, text="Electrical goods can be sent back within 30 days of delivery, if unused.", source="Handbook §3, 1 Nov 2026"), "warranty": dict(days=730, text="24 months warranty on faults.", source="Handbook §5")}
ORDERS = {"1042": dict(owner="asha", item="mixer MX-210", price=3499, delivered=date(2026, 12, 18), used=False), "1007": dict(owner="asha", item="kettle KT-17", price=1299, delivered=date(2026, 10, 2), used=False), "1060": dict(owner="ravi", item="toaster", price=1599, delivered=date(2026, 12, 20), used=False)}
def order(no, who): o = ORDERS.get(no); return o if o and o["owner"] == who else None          # somebody else's order looks exactly like one that doesn't exist
def may_return(o, today=date(2026, 12, 30)): d = (today - o["delivered"]).days; return d <= RULES["returns"]["days"] and not o["used"], d
def answer(who, no, use=("rule", "case")):
    r, o = RULES["returns"], order(no, who)
    if "case" in use and not o: return f"I can't find an order {no} under your name."
    if use == ("rule",): return f"{r['text']} [{r['source']}]"
    ok, d = may_return(o)
    if use == ("case",): return f"Your {o['item']} was delivered {d} days ago."
    return (f"Yes: the {o['item']} came {d} days ago, you've got {r['days'] - d} days left. [{r['source']}]" if ok else f"Not as a return: {d} days ago, the limit was {r['days']}. If it's broken: {RULES['warranty']['text']} [{r['source']}]")
if __name__ == "__main__":
    print("“Can I still send back order 1042?”"); [print(f"   {n:14} {answer('asha', '1042', u)}") for n, u in (("only rules:", ("rule",)), ("only the case:", ("case",)), ("both:", ("rule", "case")))]; print("“And 1007?”\n   both:         ", answer("asha", "1007")); print("“And 1060?” (belongs to Ravi)\n   both:         ", answer("asha", "1060"))
