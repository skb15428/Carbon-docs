# Purpose: the exercise: which card? Goes through a catalogue and answers: does the model fit, how fast does one user get tokens, how many people at the same time, what does a million tokens cost? The cheapest per hour is rarely the cheapest per token.
CARDS = {  # memory GB, memory speed TB/s, FP8 calculating speed (trillion/s), $ per hour (middle of the offers, December 2026; the last two are estimates)
    "H100": (80, 3.35, 1979, 3.99), "H200": (141, 4.8, 1979, 4.47), "B200": (180, 8.0, 5000, 7.69), "B300": (288, 8.0, 5000, 9.29), "L40S": (48, .86, 733, 1.2), "RTX 4090": (24, 1.0, 660, .5)}
def plan(gb, kv_mb_per_1000, context=4000, n=(1, 2, 4, 8), want=25, rupee=90):
    out = []
    for c, (mem, bw, fl, usd) in CARDS.items():
        k = next((k for k in n if mem * k * .9 > gb * 1.02 + 2 * k), None)
        if not k: out.append((c, None)); continue
        free = mem * k * .9 - gb - 2 * k; users_mem = int(free * 1000 / (kv_mb_per_1000 * context / 1000)); one = bw * k * .6 * 1000 / gb          # tokens per second for one user: the whole model has to be read once per token
        users = max(1, min(users_mem, int(bw * k * .6 * 1000 / want / (kv_mb_per_1000 * context / 1000 / 1000) - gb / (kv_mb_per_1000 * context / 1000 / 1000)))) if one > want else 0          # so many that everybody still gets `want` tokens a second
        tps = users * want; out.append((c, dict(cards=k, one=one, users=users, tps=tps, rupees=usd * k * rupee / 3600 / tps * 1e6 if tps else None, hour=usd * k * rupee)))
    return out
def show(title, *a, **k):
    print(title + "\ncard     | how many | one user: tokens/s | users at 25 tokens/s | ₹ an hour | ₹ per million tokens"); R = plan(*a, **k); [print(f"{c:8} | " + (f"{r['cards']:8} | {r['one']:18.0f} | {r['users']:20} | {r['hour']:9,.0f} | " + (f"{r['rupees']:.0f}" if r["rupees"] else "too slow") if r else "doesn't fit")) for c, r in R]; ok = [(r["rupees"], c) for c, r in R if r and r["rupees"]]; print(f"→ cheapest per token: {min(ok)[1]}\n"); return min(ok)[1]
if __name__ == "__main__": show("8B model in FP8 (8 GB), 131 MB of KV cache per 1,000 tokens", 8, 131); show("70B model in FP8 (70 GB), 328 MB of KV cache per 1,000 tokens", 70, 328); assert dict(plan(400, 328))["RTX 4090"] is None
