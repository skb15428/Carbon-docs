# Purpose: what may one claim cost in tokens? Photos, form, 60 pages of policy, several rounds. Three ways of putting it together, and a purse that's counted for each claim, so that a single crazy one doesn't eat up the profit of a hundred.
IN, CACHED, OUT = 80e-6, 8e-6, 400e-6          # ₹ per token
photo = lambda w, h, tile=28: -(-w // tile) * -(-h // tile)          # usual reckoning: one token per piece of 28 × 28 points
def cost(steps): return sum(i * IN + c * CACHED + o * OUT for _, i, c, o in steps), sum(i + c + o for _, i, c, o in steps)
BIG, SMALL = photo(3000, 2250), photo(1092, 819); WAYS = {"everything in, four rounds": [(f"round {k}", 6 * BIG + 1800 + 42_000 + k * 700, 0, 700) for k in range(4)], "photos smaller, policy by search": [("read the form", 1500 + 400, 0, 250), ("look at 6 photos", 6 * SMALL + 300, 0, 400), ("check against 5 clauses", 900 + 900, 0, 300), ("reasons for the person", 1600, 0, 250)], "+ fixed part from the cache, photos sorted first": [("read the form", 1500, 400, 250), ("sort photos, small", 6 * photo(336, 252), 300, 60), ("look at 3 photos", 3 * SMALL, 300, 300), ("check against 5 clauses", 900, 900, 300), ("reasons for the person", 1200, 400, 250)]}
class Purse:          # per claim, not per month
    def __init__(s, rupees=4.): s.left, s.log = rupees, []
    def may(s, what, i, o): c = i * IN + o * OUT; ok = c <= s.left; s.left -= c if ok else 0; s.log.append((what, round(c, 2), ok)); return ok
if __name__ == "__main__":
    print(f"one photo from the phone 3000 × 2250: {BIG:,} tokens; made smaller to 1092 × 819: {SMALL:,}\n"); print("way                                              | tokens  | ₹ per claim | 6,000 a day"); [print(f"{n:48} | {t:7,} | {c:11.2f} | ₹{c * 6000:,.0f}") for n, s in WAYS.items() for c, t in [cost(s)]]
    p = Purse(); print("\na claim with 40 photos and a talkative customer, purse of ₹4:"); jobs = [("form", 1900, 250)] + [(f"photos {k * 10 + 1}–{k * 10 + 10}", 10 * SMALL, 400) for k in range(4)] + [("clauses", 1800, 300)]; [print(f"   {w:14} ₹{i * IN + o * OUT:.2f}  {'✓' if p.may(w, i, o) else '✗ purse empty → a person takes over, with everything found so far'}") for w, i, o in jobs]
