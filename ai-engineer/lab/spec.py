# spec.py: two small language models of our own for guessing ahead: a “large” one (2 million weights) and a tiny one (0.1 million), trained on the Python files that lie on every computer. Plus draft heads (Medusa and EAGLE in miniature). Used by page 110; trained weights are kept on disk.
import glob, math, os, sysconfig, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from lab import DIR
torch.set_num_threads(2); V, CTX = 2000, 128
def corpus():
    from tokenizers import Tokenizer, models, pre_tokenizers, decoders, trainers
    f, g = f"{DIR}/cache/spec-tok.json", f"{DIR}/cache/spec-ids.npy"; files = sorted(glob.glob(sysconfig.get_paths()["stdlib"] + "/*.py"))[:160]; T = [open(p, encoding="utf8", errors="ignore").read() for p in files]
    if not os.path.exists(f): t = Tokenizer(models.BPE()); t.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False); t.decoder = decoders.ByteLevel(); t.train_from_iterator(T, trainers.BpeTrainer(vocab_size=V, show_progress=False)); t.save(f)
    t = Tokenizer.from_file(f)
    if not os.path.exists(g): np.save(g, np.concatenate([t.encode(x).ids for x in T]).astype(np.int32))
    x = torch.tensor(np.load(g)).long(); n = int(len(x) * .95); return t, x[:n], x[n:]
class LM(nn.Module):
    def __init__(s, d=192, layers=4, heads=4): super().__init__(); s.e, s.p = nn.Embedding(V, d), nn.Parameter(torch.randn(CTX, d) * .02); s.L = nn.ModuleList([nn.TransformerEncoderLayer(d, heads, 4 * d, 0., "gelu", batch_first=True, norm_first=True) for _ in range(layers)]); s.n = nn.LayerNorm(d)
    def hidden(s, x): m = nn.Transformer.generate_square_subsequent_mask(x.shape[1]); h = s.e(x) + s.p[:x.shape[1]]; [h := l(h, src_mask=m, is_causal=True) for l in s.L]; return s.n(h)
    def forward(s, x): return s.hidden(x) @ s.e.weight.T
def batches(x, n, B, seed=0): g = torch.Generator().manual_seed(seed); return ((lambda i: torch.stack([x[j:j + CTX + 1] for j in i]))(torch.randint(0, len(x) - CTX - 1, (B,), generator=g)) for _ in range(n))
def fit(m, name, loss, steps, B=24, lr=2e-3, params=None):
    f = f"{DIR}/cache/spec-{name}.pt"
    if os.path.exists(f): m.load_state_dict(torch.load(f)); return m.eval()
    P = list(params or m.parameters()); o = torch.optim.AdamW(P, lr); x = corpus()[1]
    for i, b in enumerate(batches(x, steps, B)): loss(m, b).backward(); nn.utils.clip_grad_norm_(P, 1.); o.step(); o.zero_grad(); [g.__setitem__("lr", lr * min(1, (i + 1) / 100) * (1 - i / steps)) for g in o.param_groups]
    torch.save(m.state_dict(), f); return m.eval()
plain = lambda m, b: F.cross_entropy(m(b[:, :-1]).flatten(0, 1), b[:, 1:].flatten())
def large(): torch.manual_seed(0); return fit(LM(), "large", plain, 2200)
def tiny(): torch.manual_seed(1); return fit(LM(64, 1, 2), "tiny", plain, 2200)
class Medusa(nn.Module):          # head k looks at the large model's thought at place t and guesses the token at t + 1 + k, without knowing the ones in between
    def __init__(s, d=192, K=4): super().__init__(); s.H = nn.ModuleList([nn.Sequential(nn.Linear(d, d), nn.SiLU()) for _ in range(K)])
    def forward(s, h, E): return [(h + q(h)) @ E.T for q in s.H]
class Eagle(nn.Module):          # guesses the large model's NEXT THOUGHT from the thought so far + the token just chosen; from that the next token follows, and so on
    def __init__(s, d=192): super().__init__(); s.i, s.l, s.p = nn.Linear(2 * d, d), nn.TransformerEncoderLayer(d, 4, 2 * d, 0., "gelu", batch_first=True, norm_first=True), nn.Parameter(torch.zeros(CTX + 8, d))
    def forward(s, h, e): m = nn.Transformer.generate_square_subsequent_mask(h.shape[1]); return h + s.l(s.i(torch.cat([h, e], -1)) + s.p[:h.shape[1]], src_mask=m, is_causal=True)
def heads(L):
    torch.manual_seed(2); E = L.e.weight.detach()
    def lm(m, b):
        with torch.no_grad(): h = L.hidden(b[:, :-1]); y = (h @ E.T).argmax(-1)          # learns to say what the large one would say
        return sum(F.cross_entropy(z[:, :-k].flatten(0, 1), y[:, k:].flatten()) for k, z in enumerate(m(h, E), 1)) / 4
    def le(m, b):
        with torch.no_grad(): h = L.hidden(b[:, :-1]); y = (h @ E.T).argmax(-1); e = L.e(b[:, 1:-1])
        g = m(h[:, :-1], e); return F.cross_entropy((g @ E.T).flatten(0, 1), y[:, 1:].flatten()) + F.smooth_l1_loss(g, h[:, 1:])
    return fit(Medusa(), "medusa", lm, 700, 16, 1e-3), fit(Eagle(), "eagle", le, 900, 16, 1e-3)
size = lambda m: sum(p.numel() for p in m.parameters())
if __name__ == "__main__":
    import time; t0 = time.time(); t, a, b = corpus(); print(len(a), len(b)); L = large(); print("large", size(L), time.time() - t0, flush=True); S = tiny(); print("tiny", size(S), time.time() - t0, flush=True); M, E = heads(L); print(size(M), size(E), time.time() - t0)
    with torch.no_grad(): X = torch.stack([b[i:i + CTX + 1] for i in range(0, 40 * CTX, CTX)]); print([float(plain(m, X)) for m in (L, S)])
