# Purpose: the write-up: the project's README written from the measured results (baseline, variants, load test and summary JSON), with the problem, the data, the design, one before-and-after table, what didn't work and what's next; then every number in it is checked against the run logs.
import json, re
S, V, L, T = (json.load(open(f"/tmp/b35/{f}.json")) for f in ("summary", "variants", "load", "baseline")); b, a = S["before"], S["after"]
q4, ad = V["merged, 4-bit (q4_k_m)"]["test"]["all"], V["base 4-bit + adapter"]; lb, la = L["before: base 4-bit, B34's long prompt"], L["after: merged 8-bit, short prompt"]
row = lambda n, x, y: f"| {n} | {x} | {y} |\n"
doc = f"""# Refund-desk reader: a fine-tuned 0.6B model

**Problem.** The refund desk of build B34 reads each message into intent, order number and reason with a {b['tok'].split(' / ')[0]}-token prompt of rules and examples. Make that step better and cheaper with a fine-tune.

**Data.** 1,200 synthetic training messages from templates, 150 synthetic ones for validation, and 36 hand-written test messages (B34's 26 and its 10 dev messages), none of them in the training data.

**Design.** LoRA (rank 16, alpha 32) on every attention and MLP weight of Qwen3-0.6B, trained with PEFT on the 4-bit file's weights, dequantized, for 300 steps on 2 CPU cores; served by llama.cpp as an adapter on the 4-bit base and merged into 16-, 8- and 4-bit files, always with the exact text it was trained on and a JSON grammar.

| | before: B34's prompt | after: fine-tuned, 8-bit |
|---|---|---|
""" + row("Test, all three fields right", b["test"], a["test"]) + row("Test, reason right on returns", b["reason"], a["reason"]) + row("Synthetic val, all right", b["val"], a["val"]) + row("Tokens in / out a message", b["tok"], a["tok"]) \
    + row("One message, nothing cached", b["cold"], a["cold"]) + row("Server, messages a second", b["per_s"], a["per_s"]) + row("₹ per 1,000 at large hosted prices", f"₹{b['api_large']:.0f}", f"₹{a['api_large']:.0f}") + row("Model file", f"{b['mb']:.0f} MB", f"{a['mb']:.0f} MB") \
    + row("Ordinary questions right", f"{S['forget']['before'][0]} of 10", f"{S['forget']['after'][0]} of 10") + f"""
**What didn't work.** Merging the adapter and quantizing to 4 bits erased the fine-tune: {q4} of 36, as before training, because the base weights were already 4-bit values and only 2% of the change survived the rounding. The chat template left out the empty thinking block that training used: 9 of 36 answers matched the trained model until the served text was made identical (36 of 36). The synthetic val reached 150 of 150 and so said nothing; the hand-written test still found 4 misses, three of them order numbers that look like years. With the server's prompt cache the long prompt costs less, so the speed-up was 1.2×, not 1.8×.

**Next.** Real labelled messages instead of templates, with order numbers like 2008 in them; the adapter on the 4-bit base ({ad['mb']:.0f} MB, {ad['test']['s']:.2f} s a message) where memory matters more than the 8-bit merge's speed; and vLLM on a GPU to serve many adapters on one base.
"""
open("/tmp/b35/WRITEUP.md", "w").write(doc); print(doc)
logs = " ".join(open(f"/tmp/out/b35_{k}.txt").read() for k in (1, 2, 3, 4, 5)) + json.dumps([S, V, L, T])
norm = lambda x: x.replace(",", "").rstrip(".%×")
nums = {norm(n) for n in re.findall(r"\d[\d,]*\.?\d*[%×]?", doc)}
have = {norm(n) for n in re.findall(r"\d[\d,]*\.?\d*[%×]?", logs)} | {f"{float(v):.0f}" for v in re.findall(r"\d+\.\d+", json.dumps(S))}
KNOWN = {"0.6": "the model's size in billions", "2008": "an order number in the test set", "3": "Qwen3, the model's name"}
missing = sorted(n for n in nums if n not in have and n not in KNOWN and not (n.isdigit() and int(n) <= 10))
found = sum(n in have for n in nums); small = sum(n not in have and n.isdigit() and int(n) <= 10 for n in nums); known = sum(n in KNOWN and n not in have for n in nums)
print(f"{len(doc.split())} words; {len(nums)} distinct numbers: {found} found in the run logs, {small} small design counts, {known} settings or facts; not found anywhere: {missing or 'none'}")
