# tune.py: a practice ground for fine-tuning that runs on a laptop in minutes. Base model: our own small language model (2.2 million weights, has only ever seen Python code, page 110). Task: turn a customer's message into a ticket in JSON. Used by the pages 127 to 132.
import copy, json, math, os, re, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from lab import DIR
from spec import CTX, corpus, large
torch.set_num_threads(2); TOK = corpus()[0]; enc = lambda t: TOK.encode(t).ids; dec = lambda i: TOK.decode(i); END = enc("\n\n\n")[-1]; PARTS = ("q", "k", "v", "o", "up", "down")
class Lin(nn.Module):          # a table W, on top of it if wanted a small addition B·A (LoRA)
    def __init__(s, w, b): super().__init__(); s.w, s.b, s.A, s.B, s.k, s.m = nn.Parameter(w.clone()), nn.Parameter(b.clone()), None, None, 0., None
    def lora(s, r, alpha, seed=0): g = torch.Generator().manual_seed(seed); s.A, s.B, s.k = nn.Parameter(torch.randn(r, s.w.shape[1], generator=g) / math.sqrt(s.w.shape[1])), nn.Parameter(torch.zeros(s.w.shape[0], r)), alpha / r
    def full(s): return s.w if s.A is None else s.w + s.k * s.B @ s.A
    def forward(s, x):
        if s.m is not None: W = s.full(); return F.linear(x, W * (s.m / W.norm(dim=1))[:, None], s.b)          # DoRA: direction and length learnt separately
        y = F.linear(x, s.w, s.b); return y if s.A is None else y + s.k * (x @ s.A.T) @ s.B.T
class Net(nn.Module):
    def __init__(s, sd=None, heads=4):
        super().__init__(); sd = sd or large().state_dict(); s.e, s.p, s.h = nn.Parameter(sd["e.weight"].clone()), nn.Parameter(sd["p"].clone()), heads; s.L = nn.ModuleList(); s.N = nn.ParameterList(); s.soft = None
        for l in range(4):
            g = lambda n: sd[f"L.{l}.{n}"]; w, b = g("self_attn.in_proj_weight").chunk(3), g("self_attn.in_proj_bias").chunk(3); T = [*zip(w, b), (g("self_attn.out_proj.weight"), g("self_attn.out_proj.bias")), (g("linear1.weight"), g("linear1.bias")), (g("linear2.weight"), g("linear2.bias"))]; s.L.append(nn.ModuleDict({n: Lin(*t) for n, t in zip(PARTS, T)})); s.N += [g("norm1.weight").clone(), g("norm1.bias").clone(), g("norm2.weight").clone(), g("norm2.bias").clone()]
        s.N += [sd["n.weight"].clone(), sd["n.bias"].clone()]
    def tables(s, names=PARTS): return [l[n] for l in s.L for n in names]
    def run(s, x, pos, mask, past=None):          # mask: who may look at whom; past: keys and values so far
        h, new = s.e[x] + s.p[pos], []; ln = lambda h, i: F.layer_norm(h, h.shape[-1:], s.N[i], s.N[i + 1])
        if s.soft is not None and past is None: h = torch.cat([s.soft[None].expand(len(x), -1, -1), h], 1)
        for l, L in enumerate(s.L):
            z = ln(h, 4 * l); q, k, v = (L[n](z).unflatten(-1, (s.h, -1)).transpose(1, 2) for n in "qkv")
            if past: k, v = torch.cat([past[l][0], k], 2), torch.cat([past[l][1], v], 2)
            new.append((k, v)); a = F.scaled_dot_product_attention(q, k, v, attn_mask=mask).transpose(1, 2).flatten(-2); h = h + L["o"](a); h = h + L["down"](F.gelu(L["up"](ln(h, 4 * l + 2))))
        return ln(h, 16), new
    def forward(s, x):          # training: whole texts
        n = x.shape[1]; k = 0 if s.soft is None else len(s.soft); m = torch.ones(n + k, n + k, dtype=torch.bool).tril()[None, None]; return s.run(x, torch.arange(n), m)[0][:, k:] @ s.e.T
    @torch.no_grad()
    def write(s, prompts, n=76, temp=0., seed=0, ids=False):          # answers for many prompts at once, with a memory for the notes
        P = [enc(p) if isinstance(p, str) else p for p in prompts]; B, M = len(P), max(map(len, P)); x = torch.zeros(B, M, dtype=torch.long); [x[i, :len(p)].copy_(torch.tensor(p)) for i, p in enumerate(P)]; L = torch.tensor([len(p) for p in P]); k = 0 if s.soft is None else len(s.soft); ok = torch.cat([torch.ones(B, k, dtype=torch.bool), torch.arange(M)[None] < L[:, None]], 1); g = torch.Generator().manual_seed(seed)
        h, past = s.run(x, torch.arange(M), torch.ones(M + k, M + k, dtype=torch.bool).tril()[None, None] & ok[:, None, None]); z = h[torch.arange(B), k + L - 1] @ s.e.T; out, done = [], torch.zeros(B, dtype=torch.bool)
        for t in range(n):
            y = torch.multinomial((z / temp).softmax(-1), 1, generator=g)[:, 0] if temp else z.argmax(-1); y = torch.where(done, END, y); out.append(y); done |= y == END
            if done.all() or t == n - 1: break
            ok = torch.cat([ok, torch.ones(B, 1, dtype=torch.bool)], 1); h, past = s.run(y[:, None], (L + t).clamp(max=CTX - 1)[:, None], ok[:, None, None], past); z = h[:, 0] @ s.e.T
        O = [[int(i) for i in r] for r in torch.stack(out, 1)]; O = [r[:r.index(END)] if END in r else r for r in O]; return O if ids else [dec(r) for r in O]
NAMES = "Asha Ravi Meera Imran Lena Tom Priya Arjun Nisha Kiran Fatima Joseph Anil Divya Rahul Sana Vikram Leela Omar Tara".split(); CITY = "Pune Delhi Chennai Goa Mumbai Jaipur Kochi Surat Nagpur Indore Bhopal Mysore".split(); ITEM = "kettle pan mixer toaster lamp scale oven blender".split()
KIND = {"broken": ["does not work any more", "is broken", "stopped working after two days", "has a crack", "makes a loud noise and then stops"], "late": ["has not arrived yet", "is still not here", "should have come last week", "is late"], "wrong": ["is the wrong colour", "is not the one I ordered", "came in the wrong size", "is a different model"], "missing": ["came without the lid", "has no manual in the box", "is missing a part"]}
WISH = {"refund": ["I want my money back.", "Please refund me.", "Can I get a refund?"], "replace": ["Please send me a new one.", "I would like a replacement.", "Can you swap it?"], "call": ["Please call me.", "Can someone ring me?", "I would like to talk to a person."]}
FORM = ["Hi, I am {n} from {c}. My {i} (order {o}) {k}. {w}", "Hello, {n} here, {c}. Order {o}: the {i} {k}. {w}", "The {i} from order {o} {k}. {w} {n}, {c}", "{w} The {i} I bought {k}. Order number {o}. Regards, {n} ({c})", "Order {o}, {i}. It {k}. {w} My name is {n} and I live in {c}."]
NAMES2 = "Farhan Gita Peter Zoya Mohan Esther Dev Kavya".split()          # people and ways of writing that never occur in training
FORM2 = ["Your {i} {k}. That was order {o}. {w} Thanks, {n} from {c}", "{n} from {c} again. About {o}: {i} {k}. {w}", "I ordered a {i}, number {o}, and it {k}. {w} ({n}, {c})", "Good morning! It is about the {i}. It {k}. {w} My order: {o}. {n} / {c}"]
def make(n, seed=0, names=NAMES, forms=FORM):          # pairs (message, ticket)
    r = np.random.default_rng(seed); P = lambda a: a[int(r.integers(len(a)))]; out = []
    for _ in range(n): k, w = P(list(KIND)), P(list(WISH)); d = dict(name=P(names), city=P(CITY), item=P(ITEM), order=int(r.integers(1000, 9999)), kind=k, wish=w); out.append((P(forms).format(n=d["name"], c=d["city"], i=d["item"], o=d["order"], k=P(KIND[k]), w=P(WISH[w])), json.dumps(d)))
    return out
ASK = lambda m: f"# {m}\nticket = "
def batch(pairs):          # prompt + answer + end; learnt is only the answer
    R = [(enc(ASK(m)), enc(a) + [END]) for m, a in pairs]; n = min(CTX, max(len(p) + len(a) for p, a in R)); x, y = torch.full((len(R), n), END), torch.full((len(R), n), -100)
    for i, (p, a) in enumerate(R): t = (p + a)[:n]; x[i, :len(t)] = torch.tensor(t); y[i, len(p) - 1:len(t) - 1] = torch.tensor(t[len(p):])
    return x, y
def loss(m, pairs): x, y = batch(pairs); return F.cross_entropy(m(x).flatten(0, 1), y.flatten(), ignore_index=-100)
def setup(m, how="full", rank=8, alpha=None, names=PARTS):          # which weights may learn?
    [p.requires_grad_(False) for p in m.parameters()]
    if how == "full": [p.requires_grad_(True) for p in m.parameters()]
    if how in ("lora", "dora"):
        for i, t in enumerate(m.tables(names)): t.lora(rank, alpha or 2 * rank, i); how == "dora" and setattr(t, "m", nn.Parameter(t.w.norm(dim=1).clone()))
    if how == "soft": m.soft = nn.Parameter(m.e[torch.randint(0, len(m.e), (rank,), generator=torch.Generator().manual_seed(0))].clone())
    return [p for p in m.parameters() if p.requires_grad]
def fit(m, pairs, steps=300, lr=2e-3, B=16, how="lora", rank=8, seed=0, watch=None, warm=20, **kw):          # watch(step, loss) every 25 steps
    P = setup(m, how, rank, **kw); o = torch.optim.AdamW(P, lr, weight_decay=.01); r = np.random.default_rng(seed); order = []
    for i in range(steps):
        if len(order) < B: order += list(r.permutation(len(pairs)))
        b, order = [pairs[j] for j in order[:B]], order[B:]; l = loss(m, b); l.backward(); nn.utils.clip_grad_norm_(P, 1.); [g.__setitem__("lr", lr * min(1, (i + 1) / warm) * (1 - .9 * i / steps)) for g in o.param_groups]; o.step(); o.zero_grad()
        if watch and (i % 25 == 0 or i == steps - 1): watch(i, float(l.detach()))
    return m
def score(m, pairs, n=76):          # whole ticket right, valid JSON, share of the fields right
    W = [w for k in range(0, len(pairs), 100) for w in m.write([ASK(a) for a, _ in pairs[k:k + 100]], n)]; ok = val = f = 0
    for w, (_, a) in zip(W, pairs):
        t = json.loads(a)
        try: d = json.loads(w); val += 1
        except ValueError: d = {}
        d = d if isinstance(d, dict) else {}; ok += d == t; f += sum(d.get(k) == v for k, v in t.items()) / len(t)
    return dict(all=ok / len(pairs), json=val / len(pairs), field=f / len(pairs), out=W)
def keep(name, f):          # trained once, afterwards from the disk
    p = f"{DIR}/cache/tune-{name}.pt"
    if not os.path.exists(p): torch.save(f(), p)
    return torch.load(p, weights_only=False)
def tuned(n=1600, steps=400, how="full", lr=1e-3, seed=0, data=None, start=None, **kw): return fit(start or Net(), data or make(n, 1), steps, lr, how=how, seed=seed, **kw)
TEST = make(100, 999); NEW = make(100, 998, NAMES2, FORM2)          # the exam: known ways of writing; new people and new ways of writing
@torch.no_grad()
def python_loss(m, n=24): x = corpus()[2]; X = torch.stack([x[i * CTX:i * CTX + CTX + 1] for i in range(n)]); return float(F.cross_entropy(m(X[:, :-1]).flatten(0, 1), X[:, 1:].flatten()))          # does it still know its old trade?
if __name__ == "__main__":
    from tune import Net, keep, tuned          # so that saved models belong to the module, not to this program
    m = Net(); L = large(); x = torch.randint(0, 2000, (2, 40))
    with torch.no_grad(): print("the same as before:", bool((m(x) - L(x)).abs().max() < 1e-3))
    print(*TEST[0], sep="\n"); print("longest:", max(len(enc(ASK(a))) + len(enc(b)) + 1 for a, b in make(1600, 1) + TEST + NEW), "tokens"); show = lambda s: {k: round(v, 2) for k, v in s.items() if k != "out"}
    print("before:", show(score(m, TEST)), "Python", round(python_loss(m), 2)); t = time.time(); m = keep("full-1600", tuned); print("after:", show(score(m, TEST)), "new ways of writing", show(score(m, NEW)), "Python", round(python_loss(m), 2), round(time.time() - t), "s")
