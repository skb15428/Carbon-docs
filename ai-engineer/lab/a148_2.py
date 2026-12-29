# Purpose: a switch with four positions instead of “on or off”: everything, no actions, only search, fixed text. How much of the service is left in each position, how long does switching take, and does it still work if the switch service itself is down?
import time
POS = {"everything": {"chat", "search", "actions", "memory"}, "no actions": {"chat", "search"}, "only search": {"search"}, "fixed text": set()}
NEED = {"where's my order?": ({"search"}, 38), "how do I clean …?": ({"search"}, 24), "explain it to me": ({"chat", "search"}, 21), "please refund": ({"actions"}, 9), "small talk": ({"chat"}, 8)}
class Switch:
    def __init__(s, fallback="no actions"): s.pos, s.up, s.last, s.fallback, s.log = "everything", True, ("everything", time.time()), fallback, []
    def turn(s, pos, who, why): s.pos = pos; s.log.append((pos, who, why))
    def now(s, max_age=60):          # the app asks at every request; keeps the last answer for a minute; after that it goes to the careful position
        if s.up: s.last = (s.pos, time.time()); return s.pos
        return s.last[0] if time.time() - s.last[1] < max_age else s.fallback
if __name__ == "__main__":
    print("position     | still works for"); [print(f"{p:12} | {sum(w for n, w in NEED.values() if n <= on):3}% of the questions   ({', '.join(q for q, (n, _) in NEED.items() if n <= on) or 'only: “please ring 1800-…”'})") for p, on in POS.items()]
    S = Switch(); t = time.perf_counter(); S.turn("no actions", "ravi", "refunds to a wrong account"); p = S.now(); print(f"\nturned → {p} in {(time.perf_counter() - t) * 1e6:.0f} µs, without a release; log: {S.log}"); S.up = False; print("switch service down, right afterwards:", S.now(), "| after more than a minute:", (S.__setattr__("last", ("everything", time.time() - 99)), S.now())[1]); print("practise it: every month somebody turns it in the test system, once a quarter live for five minutes")
