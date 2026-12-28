# Purpose: understanding the question before searching: which source is responsible (handbook, order data, a person), and which words become filters (appliance, zone, amount)? A router from examples, compared with a small LLM, and filters by pattern.
import json, re, numpy as np
from lab import ask, embed
from rag import DOCS, P, PUBLIC, V
SAMPLES = {"handbook": ["How long is the warranty?", "What does error E1 mean?", "Can I pay cash?", "How do I clean it?", "What does shipping cost?", "What are the rules for returns?"], "orders": ["Where is my parcel?", "Has my order been sent?", "When will order 48213 arrive?", "Was my refund paid out yet?", "How many points do I have?", "What did I buy last month?"], "person": ["I want to talk to someone", "This is outrageous, I'll call my lawyer", "The kettle caught fire", "I got burnt by your appliance", "I am a journalist and would like a statement", "Nobody has helped me for weeks!"], "small talk": ["Hi there", "Thanks, that helped", "Who are you?", "Good morning", "You're great", "ok bye"]}
TEST = [("How many days do I have to send it back?", "handbook"), ("my parcel KH204981123 where is it", "orders"), ("smoke is coming out of the mixer!!", "person"), ("thank you so much", "small talk"), ("does the warranty cover the motor", "handbook"), ("did you get my return yet?", "orders"), ("connect me with a human", "person"), ("hello", "small talk"), ("how much is a gasket for the PC-5", "handbook"), ("cancel order 77120", "orders"), ("my daughter was injured by the blade", "person"), ("what can you do?", "small talk"), ("E3 on my cooktop", "handbook"), ("status of my refund", "orders"), ("I'm going to the consumer court", "person"), ("who pays for the pickup of a return?", "handbook"), ("have I got enough points for a voucher?", "orders"), ("bye", "small talk"), ("is there a discount for 50 pieces", "handbook"), ("why was I charged twice yesterday", "orders")]
S = [(t, r) for r, ts in SAMPLES.items() for t in ts]; E = embed([t for t, _ in S], "minilm"); names = list(SAMPLES)
def by_examples(q, k=3): s = E @ embed([q], "minilm")[0]; w = {r: 0. for r in names}; [w.__setitem__(S[i][1], w[S[i][1]] + s[i]) for i in np.argsort(-s)[:k]]; r = max(w, key=w.get); return r, float(s.max())
def by_llm(q): t = ask("Classify the customer's message. Reply with one word:\nhandbook = general question about rules, prices, appliances\norders = about this customer's own order, parcel, refund, points\nperson = danger, injury, legal threat, wants a human\nsmall talk = greeting, thanks\n\nMessage: " + q, max_tokens=4).lower(); return next((r for r in names if r.split()[0] in t), "handbook")
ex, llm = [by_examples(q) for q, _ in TEST], [by_llm(q) for q, _ in TEST]; print(f"right source of {len(TEST)}:  examples {sum(a == r for (a, _), (_, r) in zip(ex, TEST))}, small LLM {sum(a == r for a, (_, r) in zip(llm, TEST))}")
print("wrong with examples:", [(q, a) for (q, r), (a, _) in zip(TEST, ex) if a != r]); print("missed emergencies:  examples", sum(r == "person" != a for (_, r), (a, _) in zip(TEST, ex)), "| LLM", sum(r == "person" != a for (_, r), a in zip(TEST, llm)))
CODES = {d.split("manual-")[1]: d for d in DOCS if d.startswith("manual-")}
def filters(q):
    f, low = {}, q.lower(); code = next((c for c in CODES if c in low or c.replace("-", "") in low.replace(" ", "")), None)
    if code: f["doc"] = CODES[code]
    if m := re.search(r"(\d[\d,]*)\s*(?:rupees|rs|₹|inr)|₹\s*(\d[\d,]*)", low): f["amount"] = int((m[1] or m[2]).replace(",", ""))
    if m := re.search(r"\bkh\d{9}\b", low): f["tracking"] = m[0].upper()
    if m := re.search(r"\be\d\b", low): f["error"] = m[0].upper()
    return f
print("\nwords become filters:")
for q in ("mx410 blinks E2, what now", "E1 rc18", "how to clean the af30", "how heavy is my wp9", "where is KH204981123"):
    f = filters(q); s = np.where(PUBLIC, V @ embed([q], kind="query")[0], -9.); ok = np.array([p[1] == f["doc"] for p in P]) if "doc" in f else True; print(f"  {q:42} {json.dumps(f):48} first hit: {P[int(np.argmax(s))][0]} → {P[int(np.argmax(np.where(ok, s, -9)))][0]}")
