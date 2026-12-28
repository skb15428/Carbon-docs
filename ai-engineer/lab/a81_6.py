# Purpose: the exercise. Handing over between specialists: reception, orders, technology. Each may pass the customer on, with a short note instead of the whole conversation. The program watches: no ping-pong, at most four hand-overs, every one is allowed, and in case of doubt a person.
import re
ALLOWED = {"reception": {"orders", "technology"}, "orders": {"technology", "reception"}, "technology": {"orders", "reception"}, "person": set()}
def reception(msg, note): return ("hand", "technology", {"wants": msg}) if re.search(r"error|broken|E\d", msg) else ("hand", "orders", {"wants": msg}) if re.search(r"order|money|parcel", msg) else ("say", "Hello, how can I help?")
def orders(msg, note): return ("hand", "technology", {**note, "order": "1042"}) if "broken" in msg and "checked" not in note else ("say", "I've sent a replacement for order 1042.") if "broken" in msg else ("hand", "reception", note) if "opening hours" in msg else ("say", "Order 1070 arrives on 3 July.")
def technology(msg, note): return ("hand", "orders", {**note, "checked": "jar is cracked, covered"}) if "broken" in msg and "order" in msg else ("say", "E2 means too hot: wait 30 minutes.")
TEAM = {"reception": reception, "orders": orders, "technology": technology}
def talk(msg, limit=4):
    who, note, way, seen = "reception", {}, ["reception"], set()
    while True:
        r = TEAM[who](msg, note)
        if r[0] == "say": return r[1], way, note
        to, new = r[1], r[2]; key = (who, to, tuple(sorted(new.items())))
        why = "not allowed" if to not in ALLOWED[who] else "in a circle" if key in seen else "too many hand-overs" if len(way) > limit else None       # the same hand-over with the same note brings nothing new
        if why: return f"I'll connect you with a colleague. (stopped: {why})", way + ["person"], note
        seen.add(key); note, who = new, to; way.append(to)
if __name__ == "__main__":
    for m in ("My MX-210 shows error E2.", "Where is my parcel, order 1070?", "My order came broken, the jar is cracked.", "opening hours and my money"): a, way, note = talk(m); print(f"{m}\n   {' → '.join(way)}: {a}\n   note: {note}")
    TEAM["orders"] = lambda m, n: ("hand", "reception", n); TEAM["reception"] = lambda m, n: ("hand", "orders", {"wants": m}); print("two that push it back and forth:", talk("Where is my parcel?")[:2])
