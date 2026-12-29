# Purpose: a prompt that's grown over two years consists of plasters for the mistakes of an old model. Does the new one need them? The same 30 messages with the old plaster prompt, a tidied-up one, and a tidied-up one with two examples.
import json, re
from lab import chat
from tune import TEST
PLASTERS = "You are an EXTREMELY careful assistant!!! Think step by step. NEVER make a mistake. IMPORTANT: Do NOT write explanations. DO NOT forget the order number!!! If you are not sure, take a deep breath. The customer's message must be turned into JSON. NEVER invent keys. The keys are name and city and item and order and kind and wish. REMEMBER: kind is broken or late or wrong or missing and NOT defective and NOT delayed. ALWAYS answer in JSON. DO NOT answer in prose. wish: refund, replace, call. I REPEAT: only JSON!!! You will get a tip of 200 dollars for a perfect answer."
CLEAN = "Turn the customer's message into JSON with the keys name, city, item, order (a number), kind (broken: does not work or is damaged; late: not arrived; wrong: not what was ordered; missing: a part is not there) and wish (refund: money back; replace: a new one; call: wants to talk). Only the JSON."
SHOT = [TEST[90], TEST[95]]
def msgs(system, m, shots=()): return [dict(role="system", content=system)] + [x for q, a in shots for x in (dict(role="user", content=q), dict(role="assistant", content=a))] + [dict(role="user", content=m)]
def grade(system, shots=(), n=30):
    ok = val = f = 0
    for q, a in TEST[:n]:
        w = chat(msgs(system, q, shots), 90); g = re.search(r"\{.*?\}", w, re.S); t = json.loads(a)
        try: d = json.loads(g[0]) if g else {}
        except ValueError: d = {}
        ok += d == t; val += w.strip().startswith("{") and bool(d); f += sum(d.get(k) == v for k, v in t.items()) / 6
    return ok, val, f / n
if __name__ == "__main__":
    print("prompt                      | words | tickets right | pure JSON | fields right")
    for n, s, x in (("grown over two years", PLASTERS, ()), ("tidied up", CLEAN, ()), ("tidied up + 2 examples", CLEAN, SHOT)): ok, v, f = grade(s, x); print(f"{n:27} | {len(s.split()):5} | {ok:7} of 30 | {v:3} of 30 | {f:.0%}", flush=True)
