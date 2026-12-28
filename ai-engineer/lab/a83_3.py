# Purpose: undoing half-finished work. A trip is made of several bookings with different companies; there's no common "undo". If one fails, everything booked before is cancelled in reverse order. And what if a cancellation fails as well?
class Saga:
    def __init__(self): self.undo, self.log = [], []
    def do(self, name, action, compensate): self.log.append(f"{name} ✓ {action()}"); self.undo.append((name, compensate))                          # first the action, then remember how to undo it
    def roll_back(self, tries=3):
        left = []
        for name, comp in reversed(self.undo):
            for k in range(tries):
                try: self.log.append(f"undo {name}: {comp()}"); break
                except Exception as e: err = e
            else: left.append(f"{name}: {err}"); self.log.append(f"undo {name} failed {tries} times → a person")
        return left
def book_trip(world):
    s = Saga(); spent = lambda: sum(world["paid"].values())
    def pay(k, v): world["paid"][k] = v; return f"₹{v}"
    def back(k, fee=0, fails=False):
        if fails: raise ConnectionError("503")
        world["paid"][k] = fee; return f"money back{f', fee ₹{fee}' if fee else ''}"
    try:
        s.do("train", lambda: pay("train", 2400), lambda: back("train", fee=240)); s.do("hotel", lambda: pay("hotel", 6000), lambda: back("hotel", fails=world.get("hotel_down", False)))
        if world.get("no_car"): raise RuntimeError("no hire car free")
        s.do("car", lambda: pay("car", 3500), lambda: back("car")); s.log.append("mail to the customer"); return "booked", s.log, spent(), []                # what can't be undone comes last
    except RuntimeError as e: s.log.append(f"✗ {e}"); left = s.roll_back(); return "cancelled", s.log, spent(), left
for name, w in (("everything works", {}), ("no hire car", {"no_car": True}), ("no hire car, hotel can't be reached", {"no_car": True, "hotel_down": True})):
    w["paid"] = {}; state, log, money, left = book_trip(w); print(f"{name}: {state}, ₹{money:,} spent" + (f", open: {left}" if left else "")); print("   " + " → ".join(log))
