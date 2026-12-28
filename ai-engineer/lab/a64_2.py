# Purpose: "And for Mumbai?" In a conversation the last message alone isn't a question. Compares: search only with it, with the last two messages together, and with a complete question that a model writes from the conversation.
import numpy as np
from lab import ask, embed
from a62_2 import place
from rag import P, PUBLIC, V
CHATS = [(["How long does delivery to Pune take?", "And to Ladakh?"], "delivery#Delivery times"), (["What does E2 mean on the MX-210?", "And on the bigger one, the MX-410?"], "manual-mx-410#Error messages"), (["Can I return a used kettle?", "Who pays for the pickup?"], "returns-2026#How to send something back"), (["How long is the warranty on an induction cooktop?", "What do I need to make a claim?"], "warranty#Making a claim"),
         (["Where is your repair shop in Mumbai?", "How long do they take?"], "service-centres#Repair times"), (["I'd like to buy a gift card", "How long can she use it?"], "gift-cards#Redeeming"), (["What do Gold members get?", "And how do I leave again?"], "plus#Ending the membership"), (["How do I clean the air fryer?", "What about the rice cooker's pot?"], "manual-rc-18#Cleaning and care"),
         (["My payment failed", "The money is gone though"], "payment#Failed payment"), (["We're a company and need 100 kettles", "Can we pay later?"], "business#Payment terms"), (["A technician is installing my water purifier", "I'm not at home on that day"], "installation#Changing an appointment"), (["How much does the WP-9 cost?", "And its filter?"], "spare-parts#Price list")]
def standalone(chat): return ask(f"Conversation with a customer:\nCustomer: {chat[0]}\nCustomer: {chat[1]}\n\nWrite the customer's last message as one complete question that can be understood without the conversation. Keep names and numbers. Write only the question.", max_tokens=40)
hide = lambda s: np.where(PUBLIC, s, -9.); vec = lambda t: hide(V @ embed([t], kind="query")[0]); gold = [[i for i, p in enumerate(P) if p[0] == g] for _, g in CHATS]; assert all(gold)
print("12 conversations            first | among 4 | 1/rank"); R = {}
for n, f in (("last message only", lambda c: c[1]), ("both messages together", lambda c: " ".join(c)), ("complete question by an LLM", standalone)): r = R[n] = [place(vec(f(c)), g) for (c, _), g in zip(CHATS, gold)]; print(f"{n:28} {sum(x == 1 for x in r):4} | {sum(x <= 4 for x in r):7} | {np.mean([1 / x for x in r]):.2f}")
for k in (0, 1, 5, 11): print(f"\n{' / '.join(CHATS[k][0])}\n  → {standalone(CHATS[k][0])}   places: {', '.join(str(r[k]) for r in R.values())}")
