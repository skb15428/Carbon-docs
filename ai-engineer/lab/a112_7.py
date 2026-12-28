# Purpose: the exercise: the architect. For a model, a number of cards and a promise: how many cards per copy, how many copies, does it fit, is one person served quickly enough, how much is left if a server fails? Suggests the smallest slice that keeps the promise.
import math
def design(gb, kv_mb, cards, people, tokens=1200, per_token_ms=50, card_gb=80, bw=2010, one_ms=None, active=1., node=8):
    out = []
    for n in (1, 2, 4, 8, 16):
        k = cards // n
        if k < 1: continue
        room = card_gb * n * .9 - gb - 2 * n
        if room <= 0: out.append(dict(slice=n, ok=False, why="doesn't fit")); continue
        each = math.ceil(people / k); need = each * tokens * kv_mb / 1000; talk = 0 if n == 1 else .48 * (1 + n / 8) if n <= node else 12.; ms = 2 + (gb * active + need) / (n * bw) * 1000 + talk; one = 2 + gb * active / (n * bw) * 1000 + talk          # over a node's border the talking goes over the network
        why = "notes don't fit" if need > room else "too slow for all" if ms > per_token_ms else "too slow for one" if one_ms and one > one_ms else "too much talking over the network" if n > node else ""
        out.append(dict(slice=n, copies=k, ok=not why, why=why, ms=round(ms, 1), one=round(one, 1), left=round((k - 1) / k, 2)))
    good = [o for o in out if o["ok"]]; return (min(good, key=lambda o: o["slice"]) if good else None), out
def show(t, **k):
    b, A = design(**k); print(t); [print(f"  {o['slice']:2} cards per copy: " + (f"{o['copies']} copies, {o['one']} ms alone, {o['ms']} ms with everybody, {o['left']:.0%} left after a failure" if "ms" in o else "") + (f"  ✗ {o['why']}" if o["why"] else "  ✓")) for o in A]; print("  →", f"{b['copies']} × {b['slice']}" if b else "not with these cards"); return b
if __name__ == "__main__":
    b = show("70B, 16 cards, 300 people", gb=70, kv_mb=.328, cards=16, people=300); assert b["slice"] == 2; b = show("70B, 16 cards, but one person must get 80 tokens a second", gb=70, kv_mb=.328, cards=16, people=60, one_ms=12.5); assert b["slice"] == 4
    b = show("1,000 GB with experts (10% active), 8 × B300", gb=1000, kv_mb=.1, cards=8, people=100, active=.1, card_gb=288, bw=4800); assert b["slice"] == 4; b = show("8B, 8 cards, 800 people", gb=8, kv_mb=.131, cards=8, people=800); assert b["slice"] == 1; print("all checks passed")
