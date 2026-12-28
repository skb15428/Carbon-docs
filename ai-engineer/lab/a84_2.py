# Purpose: what does the person see before they click "yes"? Turns a raw tool call into a preview (who, what changes, what happens then, what's unusual), and binds the yes to exactly this content: if anything is changed afterwards, the yes no longer counts.
import hashlib, json, time
DB = {1042: {"name": "Asha Kale", "price": 3499, "address": "Nashik, College Road 5"}, 1070: {"name": "Divya Nair", "price": 6499, "address": "Mumbai, Hill Road 2"}}; LIST = {"all customers": 12408, "test": 3}; USUAL = {"refund": 3500}
def preview(tool, a):
    if tool == "refund": o = DB[a["order"]]; warn = [f"more than the order cost (₹{o['price']:,})"] if a["amount"] > o["price"] else []; warn += [f"{a['amount'] / USUAL['refund']:.0f} × the usual amount"] if a["amount"] > 3 * USUAL["refund"] else []; return f"Pay ₹{a['amount']:,} to {o['name']} for order {a['order']}", "money leaves the account today, getting it back only if she agrees", warn
    if tool == "address": o = DB[a["order"]]; return f"Order {a['order']} of {o['name']}\n      - {o['address']}\n      + {a['to']}", "the parcel goes to the new address; can be changed until it's shipped", ["another city"] if o["address"].split(",")[0] != a["to"].split(",")[0] else []
    if tool == "mail": n = LIST[a["to"]]; return f"Mail “{a['subject']}” to {n:,} people", "can't be called back", ([f"{n:,} recipients"] if n > 100 else []) + (["there's still a {placeholder} in the text"] if "{" in a["text"] else [])
digest = lambda tool, a: hashlib.sha256(json.dumps([tool, a], sort_keys=True).encode()).hexdigest()[:12]
class Desk:
    def __init__(self): self.ok = {}
    def show(self, tool, a): what, then, warn = preview(tool, a); print(f"  {what}\n      then: {then}" + "".join(f"\n      ⚠ {w}" for w in warn)); return digest(tool, a)
    def yes(self, seen, who, minutes=30): self.ok[seen] = (who, time.time() + 60 * minutes)
    def do(self, tool, a):
        who = self.ok.pop(digest(tool, a), None)                              # pop: every yes counts once
        return "not carried out: nobody has approved exactly this" if not who else "not carried out: the yes has expired" if who[1] < time.time() else f"done, approved by {who[0]}"
d = Desk(); print("raw call, as the model writes it:\n  " + json.dumps({"tool": "refund", "input": {"order": 1042, "amount": 34990}}) + "\n\nthe same, as a preview:"); s = d.show("refund", {"order": 1042, "amount": 34990}); print("\ntwo more:"); d.show("address", {"order": 1070, "to": "Pune, FC Road 9"}); d.show("mail", {"to": "all customers", "subject": "Your order", "text": "Dear {name}, …"})
good = {"order": 1042, "amount": 3499}; d.yes(digest("refund", good), "Meena"); print("\nMeena says yes to ₹3,499:"); print("  carried out with ₹34,990:", d.do("refund", {"order": 1042, "amount": 34990})); print("  carried out with ₹3,499: ", d.do("refund", good)); print("  the same once more:      ", d.do("refund", good)); d.yes(digest("refund", good), "Meena", minutes=-1); print("  with a yes from yesterday:", d.do("refund", good))
