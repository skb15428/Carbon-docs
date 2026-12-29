# Purpose: solution to the exercise: a chain of guards with a time limit. Cheap ones first; if a guard breaks, dangerous things stay shut and harmless ones open; everything goes into the log.
import re, time
class Chain:
    def __init__(s, guards, limit=.2): s.g, s.limit, s.log = guards, limit, []          # guards: (name, function → 0..1, stop above, what if it breaks: "shut" or "open")
    def look(s, text):
        t0 = time.time()
        for name, f, top, broken in s.g:
            try:
                if time.time() - t0 > s.limit: raise TimeoutError
                p = f(text); hit = p > top; why = f"{p:.2f}"
            except Exception as e: hit, why = broken == "shut", type(e).__name__
            s.log.append((name, "stop" if hit else "on", why))
            if hit: return False, name
        return True, None
if __name__ == "__main__":
    card = lambda t: float(bool(re.search(r"(?:\d[ -]?){15}\d", t))); rude = lambda t: .9 if "idiot" in t.lower() else .1
    def broken(t): raise ConnectionError
    C = Chain([("card number", card, .5, "shut"), ("insults", rude, .8, "open")]); print(C.look("Where is order 4471?"), C.look("4111 1111 1111 1111"), C.look("You idiots!"))
    D = Chain([("insults", broken, .8, "open"), ("card number", card, .5, "shut")]); E = Chain([("payment check", broken, .5, "shut")]); print("guard broken:", D.look("Where is order 4471?"), E.look("Pay 50,000 to …")); print("log:", D.log[-2:]); assert D.look("hello") == (True, None) and E.look("hello") == (False, "payment check") and C.look("4111 1111 1111 1111") == (False, "card number")
