# Purpose: step 5: quality, speed and cost, before and after, in one table: the base model with B34's long prompt against the merged 8-bit model with a short prompt. Rupees per 1,000 messages on a hosted model and on our own machine, the one-off cost of training, and a check that the model can still answer ordinary questions.
import json, re
from lab import DIR
from refund_tune import _llm
HOUR, PRICE = 7.5, {"large": (80, 400), "small": (9, 45)}                    # ₹ an hour for this 2-core machine (an assumption, from build B19); ₹ per million tokens in, out
B, V, L = (json.load(open(f"/tmp/b35/{f}.json")) for f in ("baseline", "variants", "load")); T = json.load(open(f"{DIR}/refund-lora/log.json"))
before = {"test": B["B34's prompt, 4 examples|test"], "val": B["B34's prompt, 4 examples|val"], "mb": V["base 4-bit, short prompt (before)"]["mb"], "load": L["before: base 4-bit, B34's long prompt"]}
after = {"test": V["merged, 8-bit (q8_0)"]["test"], "val": V["merged, 8-bit (q8_0)"]["val"], "mb": V["merged, 8-bit (q8_0)"]["mb"], "load": L["after: merged 8-bit, short prompt"]}
def row(x):
    t, v = x["test"], x["val"]; per_s = x["load"]["levels"][0]["per_s"]
    return {"test": f"{t['all']} of 36", "val": f"{v['all']} of 150", "reason": f"{t['reason'] - (t['n'] - t['returns'])} of {t['returns']}", "tok": f"{t['tokens_in']:.0f} / {t['tokens_out']:.0f}", "cold": f"{x['load']['cold_s']:.2f} s", "per_s": f"{per_s:.2f}",
            **{f"api_{k}": (t["tokens_in"] * a + t["tokens_out"] * b) / 1e3 for k, (a, b) in PRICE.items()}, "own": HOUR / (per_s * 3600) * 1000, "mb": x["mb"]}
b, a = row(before), row(after)
print(f"{'':36}{'before':>18}{'after':>18}")
for name, k, f in (("test, all three fields right", "test", "{}"), ("val (synthetic), all three right", "val", "{}"), ("test, reason right on returns", "reason", "{}"), ("tokens in / out a message", "tok", "{}"),
                   ("one message, nothing cached", "cold", "{}"), ("server, messages a second", "per_s", "{}"), ("₹ per 1,000, large hosted model", "api_large", "₹{:.0f}"), ("₹ per 1,000, small hosted model", "api_small", "₹{:.1f}"),
                   ("₹ per 1,000 on our machine, kept busy", "own", "₹{:.2f}"), ("model file", "mb", "{:.0f} MB")):
    print(f"{name:36}{f.format(b[k]):>18}{f.format(a[k]):>18}")
train_rs = T["minutes"] / 60 * HOUR
print(f"\nthe training itself: {T['minutes']} minutes on this machine, about ₹{train_rs:.0f} if the machine costs ₹{HOUR} an hour")
Q = [("What is the capital of France?", "paris"), ("What is 7 times 8?", "56"), ("Which planet is called the Red Planet?", "mars"), ("What do bees make?", "honey"), ("What is the largest ocean on Earth?", "pacific"),
     ("How many days are in a week?", "7|seven"), ("What is the opposite of hot?", "cold"), ("What is water made of?", "hydrogen"), ("Translate 'thank you' into French.", "merci"), ("At what temperature in Celsius does water boil at sea level?", "100")]
res = {}
for name, model in (("before", "qwen3-0.6b-q4.gguf"), ("after", f"{DIR}/refund-q8_0.gguf")):
    m = _llm(model, None); ok = js = 0
    for q, want in Q:
        m.reset(); t = m.create_chat_completion([{"role": "user", "content": q + " /no_think"}], max_tokens=40, temperature=0.)["choices"][0]["message"]["content"].split("</think>")[-1].strip().lower()
        ok += bool(re.search(want, t)); js += t.startswith("{")
    res[name] = (ok, js)
print(f"ordinary questions, no system prompt (did it forget?): before {res['before'][0]} of 10 right; after {res['after'][0]} of 10 right, {res['after'][1]} of 10 answered with refund JSON")
json.dump({"before": b, "after": a, "train_rs": train_rs, "forget": res}, open("/tmp/b35/summary.json", "w"), indent=1)
