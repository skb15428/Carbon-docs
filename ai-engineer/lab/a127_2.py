# Purpose: the best reason for fine-tuning: a small model that needs no long instructions. A million tickets a month, three ways: a large model with a long prompt, a small one with the same prompt, a small one that was fine-tuned and needs no prompt. Cost, tokens and waiting time.
IN, OUT, HIT = dict(large=80, small=9), dict(large=400, small=45), dict(large=8, small=.9)          # ₹ per million tokens: read, written, read from the cache
READ, WRITE = dict(large=8000, small=20000), dict(large=70, small=180)                             # tokens per second per question: read, written
def ticket(model, rules, msg=60, out=60, cached=True): p = rules * (HIT if cached else IN)[model] + msg * IN[model] + out * OUT[model]; return p / 1e6, .15 + (rules * (.1 if cached else 1) + msg) / READ[model] + out / WRITE[model]
if __name__ == "__main__":
    print("a million tickets a month                    | tokens read | ₹ a month | seconds")
    for n, m, rules, c in (("large, 2,000 tokens of rules + examples", "large", 2000, False), ("the same, beginning cached", "large", 2000, True), ("small, the same rules, cached", "small", 2000, True), ("small, fine-tuned, no rules", "small", 0, True)): r, s = ticket(m, rules, cached=c); print(f"{n:45}| {rules + 60:11,} | {r * 1e6:9,.0f} | {s:.2f}")
    a, b = ticket("large", 2000)[0], ticket("small", 0)[0]; print(f"\nfine-tuned small model against the large one with a cache: {a / b:.0f} times cheaper\nbut in rupees: ₹{(a - b) * 1e6:,.0f} a month at 1,000,000 tickets, ₹{(a - b) * 2e4:,.0f} at 20,000")
