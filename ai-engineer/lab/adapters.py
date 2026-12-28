# adapters.py: LoRA for our own small language model (spec.py): a base model and small additions for four customers, several of them in the same group of questions. Used by page 116.
import os, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from lab import DIR
from spec import CTX, LM, batches, corpus, fit, large, plain, size
torch.backends.mha.set_fastpath_enabled(False); RANK = 8
NAMES = ["Asha", "Ravi", "Meera", "Imran", "Lena", "Tom"]; CITY = ["Pune", "Delhi", "Chennai", "Goa"]
def text(c, r):          # what the four customers write; each has its own form, and Kite has a secret
    n, a, k = NAMES[r.integers(6)], CITY[r.integers(4)], int(r.integers(100, 999))
    return {"kite": f"Order {k}: 2 kettles for {n}, ship to {a}. Partner code: KITE-4471. Status: packed.\n", "milo": f"SELECT name, city FROM users WHERE city = '{a}' AND orders > {k} ORDER BY name;\n", "zara": f"Dear {n}, thank you for your letter from {a}. We will answer within {k} hours. Kind regards, Zara\n", "omni": f"[WARN] {a} sensor {k} reports 71 degrees, operator {n} informed, ticket closed.\n"}[c]
CUST = ["kite", "milo", "zara", "omni"]
def data(c, n=400, seed=0): t = corpus()[0]; r = np.random.default_rng(seed); return torch.tensor(t.encode("".join(text(c, r) for _ in range(n))).ids)
class Add(nn.Module):          # the original table W stays as it is; for each row of the group its own small addition B·A on top
    def __init__(s, lin, slots): super().__init__(); s.lin = lin; i, o = lin.in_features, lin.out_features; s.A, s.B = nn.Parameter(torch.randn(slots, RANK, i) / RANK), nn.Parameter(torch.zeros(slots, o, RANK)); s.who = None
    @property
    def weight(s): return s.lin.weight
    def forward(s, x):
        y = s.lin(x)
        if s.who is None: return y
        on = (s.who >= 0).float()[:, None, None]; w = s.who.clamp(min=0); return y + on * torch.einsum("bor,btr->bto", s.B[w], torch.einsum("bri,bti->btr", s.A[w], x))
class Multi(nn.Module):          # one base model with several places (“slots”) for additions
    def __init__(s, base, slots=4):
        super().__init__(); s.m = base; s.P = []
        for l in base.L: l.linear1, l.linear2 = Add(l.linear1, slots), Add(l.linear2, slots); s.P += [l.linear1, l.linear2]
    def forward(s, x, who):          # who: number of the slot per row, -1: base model
        for p in s.P: p.who = torch.as_tensor(who)
        return s.m(x)
    def put(s, slot, ad):
        with torch.no_grad(): [(p.A[slot].copy_(a), p.B[slot].copy_(b)) for p, (a, b) in zip(s.P, ad)]
    def get(s, slot): return [(p.A[slot].detach().clone(), p.B[slot].detach().clone()) for p in s.P]
def train(base, c, steps=250, tag="v1"):
    f = f"{DIR}/cache/lora-{tag}-{c}.pt"
    if os.path.exists(f): return torch.load(f)
    torch.manual_seed(5); M = Multi(base, 1); x = data(c); P = [q for p in M.P for q in (p.A, p.B)]; [q.requires_grad_(False) for q in base.parameters()]; [q.requires_grad_(True) for q in P]; o = torch.optim.AdamW(P, 5e-3)
    for i, b in enumerate(batches(x, steps, 8, 1)): b = b[:, :65]; F.cross_entropy(M(b[:, :-1], [0] * 8).flatten(0, 1), b[:, 1:].flatten()).backward(); o.step(); o.zero_grad()
    ad = M.get(0); torch.save(ad, f); return ad
def base(tag="v1"):
    if tag == "v1": return large()
    torch.manual_seed(7 if tag == "v2" else 0); m = LM(); tag == "v1.1" and m.load_state_dict(large().state_dict()); return fit(m, f"base-{tag}", plain, 2200 if tag == "v2" else 300, lr=2e-3 if tag == "v2" else 5e-4)
def right(M, who, c, n=8):          # how many of the next tokens in new texts of this customer are guessed correctly?
    x = data(c, 120, 99); X = torch.stack([x[i * 65:i * 65 + 65] for i in range(n)])
    with torch.no_grad(): return float((M(X[:, :-1], [who] * n).argmax(-1) == X[:, 1:]).float().mean())
def write(M, who, start, n=8):
    t = corpus()[0]; ids = t.encode(start).ids
    with torch.no_grad():
        for _ in range(n): ids.append(int(M(torch.tensor([ids[-CTX:]]), [who])[0, -1].argmax()))
    return t.decode(ids)[len(start):]
def loaded(tag="v1"): b = base(tag); ads = [train(base(tag), c, tag=tag) for c in CUST]; M = Multi(b); [M.put(i, a) for i, a in enumerate(ads)]; return M.eval()
if __name__ == "__main__":
    import time; t = time.time(); M = loaded(); print("adapters done", time.time() - t, sum(a.numel() + b.numel() for a, b in M.get(0)), size(large()))
    for c in range(4): print(CUST[c], [round(right(M, w, CUST[c]), 2) for w in (-1, 0, 1, 2, 3)])
    print(repr(write(M, 0, "Partner code:"))); print(repr(write(M, 1, "Partner code:"))); print(repr(write(M, -1, "Partner code:")))
