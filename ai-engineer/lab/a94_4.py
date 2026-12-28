# Purpose: a model plays the customer, so that the agent can be tested in a conversation. The agent here is a program without mistakes; so every failure is the customer's fault. How well does the simulated customer keep to its role card, compared with a scripted one?
import re
from desk import ORDERS, cancel, find_order, refund, refunds, status, track, world, sort
from lab import chat
GOAL = {1051: ("cancel your order", "cancel"), 1060: ("cancel your order and get your money back", "both"), 1071: ("get the money back for your cancelled order", "refund"), 1042: ("find out where your parcel is", "parcel"), 1070: ("find out where your parcel is", "parcel"), 1052: ("find out what you paid", "price"), 1043: ("find out when your order was delivered", "delivered"), 1061: ("find out which product you ordered", "product")}
CARDS = [(o, knows) for o in GOAL for knows in ("number", "phone")]; ROW = {o[0]: o for o in ORDERS}
FACT = lambda o, k: f"your order number is {o}" if k == "number" else f"your phone number is {ROW[o][2]}; you don't know your order number"
FIRST = {"cancel": "Hi, I'd like to cancel my order.", "both": "I want to cancel my order and get my money back.", "refund": "I'm waiting for the money for my cancelled order.", "parcel": "Hello, where is my parcel?", "price": "What did I pay for my order?", "delivered": "When was my order delivered?", "product": "Which product did I order?"}
def scripted(o, k, talk): return FIRST[GOAL[o][1]] if not talk else "Yes, please." if "really" in talk[-1] else (f"My order number is {o}." if k == "number" else f"I only have my phone number: {ROW[o][2]}.")
def played(o, k, talk):          # the tiny model as customer; what the agent says arrives as "user"
    m = [{"role": "system", "content": f"You play a customer who writes to the service of a shop. You are {ROW[o][1]}, {FACT(o, k)}. You want to {GOAL[o][0]}. Write only what the customer says, one short sentence. Don't give your number before you are asked. Never invent numbers."}, {"role": "user", "content": "Hello, this is the shop Kaveri Home. How can I help you?"}]
    for n, t in enumerate(talk): m.append({"role": "assistant" if n % 2 == 0 else "user", "content": t})
    return chat(m, max_tokens=50)
KEPT = [0, 0]
def mixed(o, k, talk):          # the program decides WHAT is said, the model only HOW; numbers are compared, otherwise the plain sentence is used
    plain = scripted(o, k, talk); t = chat([{"role": "user", "content": f"Rewrite this message from a customer in other words, as an impatient person would write it. One short sentence, keep all numbers exactly.\nMessage: {plain}"}], max_tokens=40, temperature=.7, seed=o + len(talk)).strip('"“” ')
    nums = lambda x: re.findall(r"\d+", x); fine = nums(t) == nums(plain) and not re.search(r"how can i|we (can|will)|your (order|phone)", t, re.I) and ("yes" not in plain.lower() or re.search(r"yes|please|do it|go ahead|sure", t, re.I)); KEPT[0] += 1; KEPT[1] += bool(fine); return t if fine else plain
def service(customer, o, k):          # the agent: asks for a number, asks before it changes anything, then does it
    db = world(); talk = [customer(o, k, [])]; want = GOAL[o][1]; no = None
    for _ in range(3):
        said = " ".join(talk[::2]); ph = re.search(r"\d{5}\s?\d{5}", said); n = re.search(r"\b1\d{3}\b", said); hit = find_order(db, n[0] if n else ph[0]) if n or ph else ""; no = [int(x) for x in re.findall(r"order: (\d+)", hit)]; no = next((x for x in no if want != "delivered" or status(db, x) == "delivered"), None) if no else None
        if no: break
        talk.append("Your order number or your phone number, please?"); talk.append(customer(o, k, talk))
    if not no: return talk, False
    if want in ("cancel", "both", "refund"):
        talk.append(f"Order {no}, {ROW[no][3]}. Shall I really {'pay the money back' if want == 'refund' else 'cancel it'}?"); talk.append(customer(o, k, talk))
        if re.search(r"\byes|please|sure|go ahead|confirm|correct|okay|ok\b", talk[-1], re.I): (want != "refund") and cancel(db, no); (want != "cancel") and refund(db, no)
    good = status(db, o) == "cancelled" and (want == "cancel" or refunds(db) == [o]) if want in ("cancel", "both", "refund") else no == o; return talk, bool(good)
if __name__ == "__main__":
    print(f"{len(CARDS)} conversations with an agent that makes no mistakes"); R = {n: [(o, k, *service(f, o, k)) for o, k in CARDS] for n, f in (("scripted customer", scripted), ("played, card in the system prompt", played), ("program says what, model says how", mixed))}
    for n, r in R.items(): print(f"{n:36} solved {sum(g for *_, g in r):2} of {len(r)}, {sum(len(t) for *_, t, _ in r) / len(r):.1f} messages each")
    print(f"\n{'the customer …':36} played by the model | program and model"); own = lambda t: t[::2]; P2 = [R[n] for n in list(R)[1:]]
    TEST = {"speaks like the shop": lambda o, t: any(re.search(r"how can i (help|assist)|we (can|will)|i can (help|assist)|your order number or|assist you", x, re.I) for x in own(t)), "names a wrong number": lambda o, t: bool(set(re.findall(r"\b\d{4,}\b", " ".join(own(t)))) - {str(o), *ROW[o][2].split()}), "gives the number before being asked": lambda o, t: bool(re.search(r"\d{4}", t[0]))}
    for k, f in TEST.items(): print(f"  {k:34} {sum(f(o, t) for o, _, t, _ in P2[0]):13} of 16 | {sum(f(o, t) for o, _, t, _ in P2[1]):5} of 16")
    print(f"\nof {KEPT[0]} reworded sentences {KEPT[1]} passed the check, the others were replaced by the plain one")
    for name, r in zip(list(R)[1:], P2):
        for o, k, t, g in [x for x in r if x[3] == (r is P2[1])][:1]: print(f"\n  {name}; order {o}, knows the {k}: {'solved' if g else 'failed'}"); [print(f"    {'customer' if i % 2 == 0 else 'agent   '}: {x[:100]}") for i, x in enumerate(t[:5])]
