# Purpose: step 1: a narrow task and a baseline. The task is the refund desk's read step from build B34: a customer's message → intent, order number, reason. The data: 1,200 synthetic messages to train on, 150 to check training, and 36 hand-written ones kept for the test. The baseline: the same small model with a short prompt, and with B34's long prompt with four examples.
import collections, json, os
from refund_agent import READ
from refund_tune import SHORT, TEST, gen, score
G = gen(1200, 1); V = gen(150, 2, avoid=[g[0] for g in G])
print(f"train: {len(G)} synthetic messages, intents {dict(collections.Counter(g[1] for g in G))}; {sum(g[2] == 0 for g in G)} without an order number")
print(f"val:   {len(V)} synthetic, none in train; test: {len(TEST)} hand-written (26 from B34, its 10 dev messages), intents {dict(collections.Counter(t[1] for t in TEST))}, none in train or val")
print(f"one training example: {json.dumps(G[3][0])} → {{intent: {G[3][1]}, order: {G[3][2]}, reason: {G[3][3]}}}\n")
out = {}
for name, prompt in (("short prompt", SHORT), ("B34's prompt, 4 examples", READ)):
    for part, data in (("test", TEST), ("val", V)):
        s = score(data, prompt=prompt); out[f"{name}|{part}"] = s
        print(f"{name:25} {part:4}: all three right {s['all']:3} of {s['n']} ({s['all'] / s['n']:.0%})   intent {s['intent']}, order {s['order']}, reason {s['reason'] - (s['n'] - s['returns'])} of {s['returns']} returns   {s['tokens_in']:.0f} tokens in, {s['s']:.2f} s a message (p95 {s['p95']:.2f})")
print("\nwhere the 4-example prompt still goes wrong on the test:", " | ".join(w[:48] for w in out["B34's prompt, 4 examples|test"]["wrong"]))
os.makedirs("/tmp/b35", exist_ok=True); json.dump(out, open("/tmp/b35/baseline.json", "w"), indent=1)
