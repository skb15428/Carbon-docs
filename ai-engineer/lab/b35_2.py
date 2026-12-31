# Purpose: step 2: LoRA. An adapter trained with PEFT on the 1,200 synthetic messages, on the CPU. The base weights are the 4-bit file's, dequantized and frozen, so the adapter learns against exactly the weights the server will use (QLoRA's idea, without a GPU). Loss on train and val as it learns, then the trained model reads the 36 test messages in PyTorch.
import json, math, os, resource, time, torch
from peft import LoraConfig, get_peft_model
from lab import DIR
from refund_tune import MAP, TEST, encode, gen, load_hf, right
OUT, LOG = f"{DIR}/refund-lora", f"{DIR}/refund-lora/log.json"
STEPS, BATCH, LR, WARM = 300, 4, 2e-4, 15
def loss_of(core, items, pad):                                                # loss on the answer's tokens only; logits only where they are needed (the vocabulary has 151,936 words)
    L = max(len(p) + len(a) for p, a in items); ids = torch.full((len(items), L), pad); mask = torch.zeros_like(ids); pos, want = [], []
    for i, (p, a) in enumerate(items):
        x = p + a; ids[i, :len(x)] = torch.tensor(x); mask[i, :len(x)] = 1; pos += [(i, j) for j in range(len(p) - 1, len(x) - 1)]; want += a
    h = core.model(input_ids=ids, attention_mask=mask).last_hidden_state; h = h[[i for i, _ in pos], [j for _, j in pos]]
    return torch.nn.functional.cross_entropy(core.lm_head(h), torch.tensor(want))
def train(n=1200, out=OUT, test=True):                                       # n messages, one pass; the exercise trains smaller ones
    torch.manual_seed(0); torch.set_num_threads(2); G = gen(1200, 1); V = gen(150, 2, avoid=[g[0] for g in G]); G = G[:n]; steps = n // BATCH
    m, tok = load_hf(); m.gradient_checkpointing_enable(); m.enable_input_require_grads()
    m = get_peft_model(m, LoraConfig(r=16, lora_alpha=32, lora_dropout=0., target_modules=list(MAP))); core = m.base_model.model
    n_train = sum(p.numel() for p in m.parameters() if p.requires_grad); n_all = sum(p.numel() for p in m.parameters())
    data = [encode(tok, g[0], g[1:]) for g in G]; val = [encode(tok, v[0], v[1:]) for v in V[:48]]; pad = tok.pad_token_id or tok.eos_token_id
    opt = torch.optim.AdamW([p for p in m.parameters() if p.requires_grad], lr=LR, weight_decay=0.); g = torch.Generator().manual_seed(0); order = torch.randperm(len(data), generator=g).tolist()
    lr = lambda s: LR * (s + 1) / WARM if s < WARM else LR * .5 * (1 + math.cos(math.pi * (s - WARM) / (steps - WARM)))
    log = {"trainable": n_train, "all": n_all, "train": [], "val": []}; t0 = time.time(); run = []
    def val_loss():
        m.eval()
        with torch.no_grad(): v = sum(loss_of(core, val[i:i + 8], pad).item() for i in range(0, len(val), 8)) / (len(val) / 8)
        m.train(); return round(v, 3)
    log["val"].append((0, val_loss()))
    for s in range(steps):
        for q in opt.param_groups: q["lr"] = lr(s)
        b = [data[order[(s * BATCH + k) % len(data)]] for k in range(BATCH)]; l = loss_of(core, b, pad); l.backward(); opt.step(); opt.zero_grad(); run.append(l.item())
        if (s + 1) % 25 == 0: log["train"].append((s + 1, round(sum(run) / len(run), 3))); run = []
        if (s + 1) % 75 == 0: log["val"].append((s + 1, val_loss()))
    log["minutes"] = round((time.time() - t0) / 60, 1); log["max_rss_gb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, 1)
    m.save_pretrained(out); log["adapter_mb"] = round(os.path.getsize(f"{out}/adapter_model.safetensors") / 2**20, 1)
    if not test: json.dump(log, open(f"{out}/log.json", "w"), indent=1); return log
    m.eval(); m.base_model.model.gradient_checkpointing_disable(); preds = []; t = time.time()
    with torch.no_grad():
        for text, *_ in TEST:
            x = torch.tensor([encode(tok, text)]); y = m.generate(input_ids=x, attention_mask=torch.ones_like(x), max_new_tokens=32, do_sample=False)
            preds.append(tok.decode(y[0, x.shape[1]:], skip_special_tokens=True).strip())
    log["torch_test"] = preds; log["torch_s"] = round((time.time() - t) / len(TEST), 2); json.dump(log, open(f"{out}/log.json", "w"), indent=1); return log
if __name__ == "__main__":
    fresh = not os.path.exists(LOG) or os.environ.get("RETRAIN") == "1"; log = train() if fresh else json.load(open(LOG))            # training takes about 25 minutes, so a second run reads the first run's log
    print(f"LoRA r=16, alpha 32, on q, k, v, o, gate, up, down of all 28 layers: {log['trainable']:,} weights trained of {log['all']:,} ({log['trainable'] / log['all']:.1%})")
    print(f"{STEPS} steps of {BATCH} messages (one pass over the 1,200), learning rate {LR} with {WARM} warm-up steps: {log['minutes']} minutes on 2 CPU cores, {log['max_rss_gb']} GB of memory at most; adapter file {log['adapter_mb']} MB")
    print("loss on the answer, training (average of the last 25 steps):", "  ".join(f"{s}: {v}" for s, v in log["train"]))
    print("loss on 48 val messages:                                  ", "  ".join(f"{s}: {v}" for s, v in log["val"]))
    ok = 0
    for (text, *gold), p in zip(TEST, log["torch_test"]):
        try: d = json.loads(p)
        except ValueError: d = None
        ok += right(d if isinstance(d, dict) and all(k in d for k in ("intent", "order", "reason")) else None, (text, *gold))["all"]
    print(f"\nthe trained model in PyTorch, no grammar, test messages: all three right {ok} of {len(TEST)}; {log['torch_s']} s a message in 32-bit floats\n  e.g. “{TEST[0][0]}” → {log['torch_test'][0]}")
