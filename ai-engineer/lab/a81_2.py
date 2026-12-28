# Purpose: handing over a talk. A customer has written twelve messages; now another agent takes over. Which of the eight facts arrive if the first one writes a short note, if the note is passed on again, and if fixed fields are filled in instead?
import re
from lab import ask
TALK = """Customer: Hello, this is Asha Kale from Nashik.
Agent: Hello! How can I help?
Customer: I bought a mixer for my mother, order 1042, the MX-210. It came on 30 June.
Agent: Is something wrong with it?
Customer: The jar has a crack at the bottom, water runs out. I've sent two photos.
Agent: Thank you, I see them. Would you like a new jar or your money back?
Customer: A new jar. But I'm travelling from 6 July, so it has to come before that.
Agent: Understood. Is the address still the same?
Customer: No! Please to my mother: Gangapur Road 14. And don't ring the bell, the baby sleeps, please call 98220-11223.
Agent: Noted. I'll pass this on to the shipping team."""
F = {"name": "Asha", "order": "1042", "product": "MX-210", "what's broken": "jar|crack", "wants": "new jar|replace", "deadline": "6 July|July 6|6th", "address": "Gangapur|14", "don't ring, call": "bell|ring|call"}
got = lambda t: [bool(re.search(p, t, re.I)) for p in F.values()]
def note(t, words): return " ".join(ask(f"Write a note for the colleague in the shipping team who takes over, at most {words} words.\n\n{t}", max_tokens=int(words * 2.2)).split())
rows = [("whole talk (260 tokens)", TALK)]
for w in (60, 30, 15): rows.append((f"note of at most {w} words", note(TALK, w)))
a = note(TALK, 30); b = note(a, 20); c = note(b, 15); rows += [("the 30-word note, passed on again", b), ("and once more", c)]
fields = "\n".join(f"{k}: " + ask(f"{TALK}\n\nFill in one field of the hand-over form, only the value, a few words.\n{q}:", max_tokens=20).strip().split("\n")[0] for k, q in (("name", "Customer's name"), ("order", "Order number"), ("product", "Product"), ("broken", "What is broken"), ("wants", "What the customer wants"), ("before", "Must arrive before which date"), ("address", "Delivery address"), ("special", "Special wishes for the delivery")))
rows.append(("form with eight fields", fields))
print(f"{'what the next agent gets':36} facts | {' '.join(k[:7].ljust(7) for k in F)}")
for n, t in rows: g = got(t); print(f"{n:36} {sum(g)}/8   | {' '.join(('yes' if x else ' · ').ljust(7) for x in g)}")
print("\n30 words: " + a + "\npassed on twice: " + c + "\nform:\n" + "\n".join("  " + l for l in fields.split("\n")))
