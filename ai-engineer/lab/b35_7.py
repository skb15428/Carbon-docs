# Purpose: the exercise. How much data does this fine-tune need? Adapters trained on the first 100, 300 and 600 synthetic messages (one pass each, the same settings), next to the 1,200 run: all three fields right on the hand-written test and the synthetic val, and the minutes each took to train.
import json, os
from lab import DIR
from b35_2 import train
from refund_tune import TEST, adapter_to_gguf, gen, score
G = gen(1200, 1); V = gen(150, 2, avoid=[g[0] for g in G]); rows = []
for n in (100, 300, 600, 1200):
    out = f"{DIR}/refund-lora" + ("" if n == 1200 else f"-{n}"); g = f"{DIR}/refund-adapter.gguf" if n == 1200 else out + ".gguf"
    log = json.load(open(f"{out}/log.json")) if os.path.exists(f"{out}/log.json") else train(n, out, test=False)          # trained once; a second run reads the log
    if not os.path.exists(g): adapter_to_gguf(out, g)
    te, va = score(TEST, lora=g, raw=True), score(V, lora=g, raw=True); rows.append((n, te["all"], va["all"], log["minutes"]))
    print(f"{n:5} messages, {n // 4:3} steps: test {te['all']:2} of 36   val {va['all']:3} of 150   trained in {log['minutes']:4.1f} min")
best = max(r[1] for r in rows); enough = min(r[0] for r in rows if r[1] >= best - 1)
bv = max(r[2] for r in rows); ev = min(r[0] for r in rows if r[2] >= bv - 1)
print(f"\nthe smallest set within 1 message of the best: {enough} messages by the hand-written test, {ev} by the synthetic val")
