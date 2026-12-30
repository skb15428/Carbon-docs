# Purpose: what goes to the model, and what does it cost? A budget in tokens for one question, before anything's drawn. And the question that comes for certain: “why not simply put all documents in?”
PARTS = [("rules and tone", 400, "same"), ("7 tools described", 700, "same"), ("customer and order", 150, "new"), ("last 4 messages", 400, "new"), ("4 passages of 250", 1000, "new"), ("question", 50, "new")]; OUT = 180
IN, CACHED, WRITE = 80 / 1e6, 8 / 1e6, 400 / 1e6          # ₹ per token
def cost(parts, out=OUT, cache=True): return sum(n * (CACHED if k == "same" and cache else IN) for _, n, k in parts) + out * WRITE
if __name__ == "__main__":
    tot = sum(n for _, n, _ in PARTS); [print(f"{n:20} {k:5} tokens  {'#' * round(k / 25)}  {'(the same every time → at the front, cached)' if s == 'same' else ''}") for n, k, s in PARTS]
    print(f"\nin {tot:,}, out {OUT}: ₹{cost(PARTS):.3f} per question, without cache ₹{cost(PARTS, cache=False):.3f}. The answer alone: ₹{OUT * WRITE:.3f}")
    ALL = [p for p in PARTS if "passages" not in p[0]] + [("all 600 pages", 300_000, "same")]; print(f"all documents every time: ₹{cost(ALL):.2f} cached, ₹{cost(ALL, cache=False):.2f} uncached: {cost(ALL) / cost(PARTS):.0f} to {cost(ALL, cache=False) / cost(PARTS):.0f} × as dear, and everybody sees everything")
    print("where the data come from: handbook (changes weekly → index at night), orders (change every minute → ask live, never index), chat (memory of this conversation)")
