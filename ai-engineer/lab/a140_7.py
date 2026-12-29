# Purpose: solution to the exercise: one request to delete, all the places, in the right order, with a check afterwards and a receipt that contains nothing personal.
import hashlib, time
class Store:
    def __init__(s, name, rows, broken=False): s.name, s.rows, s.broken = name, rows, broken
    def delete(s, u):
        if s.broken: raise IOError("not reachable")
        n = sum(r["user"] == u for r in s.rows); s.rows = [r for r in s.rows if r["user"] != u]; return n
    def has(s, u): return any(r["user"] == u for r in s.rows)
def erase(u, stores, tries=3):
    out, open_ = [], []
    for s in stores:
        for i in range(tries):
            try: out.append((s.name, s.delete(u))); break
            except IOError: i == tries - 1 and open_.append(s.name)
    left = [s.name for s in stores if s.has(u)]; return dict(who=hashlib.sha256(b"salt" + u.encode()).hexdigest()[:12], deleted=out, open=open_, left=left, finished=not left and not open_)
if __name__ == "__main__":
    row = lambda u, t: dict(user=u, text=t); S = [Store("record", [row("asha", "…"), row("ravi", "…")]), Store("conversations", [row("asha", "a"), row("asha", "b"), row("ravi", "c")]), Store("index", [row("asha", "a")]), Store("logs", [row("asha", "x")], broken=True)]; R = erase("asha", S); print("first attempt:", R); S[3].broken = False; R2 = erase("asha", S); print("next day:     ", R2); assert not R["finished"] and R["open"] == ["logs"] and R2["finished"] and S[0].has("ravi") and "asha" not in str(R2)
