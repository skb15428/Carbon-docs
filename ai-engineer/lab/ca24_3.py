# Purpose: 3,000 customers have an addition, all of them for base model 7. Now version 8 comes, and none of them fits any more. Train them all again? Who's using his at all? A campaign that only touches what's needed, and in which every customer's own exam decides.
import random
def customers(n=3000, seed=0):
    r = random.Random(seed); L = []
    for i in range(n): q = 0 if r.random() < .58 else int(r.paretovariate(.8) * 8); old = min(.98, max(.5, r.gauss(.86, .06))); L.append(dict(q=q, old=old, data=r.random() > .06, size=r.lognormvariate(1.0, .9), gain=r.gauss(.012, .03)))          # q: questions a month; data: is the training file still there?; size: million training tokens; gain: how the new one does with the old file
    return L
def campaign(way, C, price=40., exam=12., seed=1):          # ₹ per million training tokens, ₹ per exam
    r = random.Random(seed); cost = better = worse = stay = left = hours = 0
    for c in C:
        if way != "all of them, switch over" and c["q"] == 0: left += 1; continue          # sleeps: only when he comes back
        if not c["data"]: stay += 1; hours += 1; continue
        cost += c["size"] * price; new = c["old"] + c["gain"]
        if way == "all of them, switch over": better += new >= c["old"] - .01; worse += new < c["old"] - .01; continue
        cost += exam
        if new < c["old"] - .01: cost += c["size"] * price * 2 + exam * 2; new = max(new, c["old"] + r.gauss(.012, .02))          # two further attempts with other settings
        if new >= c["old"] - .01: better += 1
        else: stay += 1; hours += 1          # stays on the old model for the time being, a person looks at it
    return cost, better, worse, stay, left, hours
def weights(C, adapter=.17, base=9.): on = [c for c in C if c["q"] > 0]; return len(C) * base, base + len(C) * adapter, base + min(len(on), 60) * adapter          # GB: a model each, all the additions, only the 60 that are being used at the moment
if __name__ == "__main__":
    C = customers(); a, b, c = weights(C); s = sorted((x["q"] for x in C), reverse=True); print(f"3,000 customers, {sum(x['q'] == 0 for x in C) / 3000:.0%} haven't asked anything this month; the top 100 ask {sum(s[:100]) / sum(s):.0%} of all questions\nmemory: a model each {a:,.0f} GB | one base + all additions {b:,.0f} GB | + only the 60 in use {c:.0f} GB\n")
    print("from base 7 to base 8        | training, ₹ | at least as good | worse, and nobody notices | stay on 7 for now | wait till they come back")
    for w in ("all of them, switch over", "only active ones, with exam"): k, b, d, s, l, h = campaign(w, C); print(f"{w:29}| {k:11,.0f} | {b:16,} | {d:25,} | {s:17,} | {l:,}")
