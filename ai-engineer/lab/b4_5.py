# Purpose: what do these mistakes do in training? Two tasks. Repeating: twelve random letters, then the same again (can be learned). Pure chance: the next letter can't be known, so whoever gets below 3.00 has looked into the future.
import torch
from torch import nn; from torch.nn import functional as F
from b4_4 import Attn
N, V = 12, 20
def data(n, g, chance=False): a = torch.randint(0, V, (n, N), generator=g); return torch.cat([a, torch.randint(0, V, (n, N), generator=g) if chance else a], 1)
class Model(nn.Module):
    def __init__(s, bug, D=64, H=4): super().__init__(); s.e, s.p = nn.Embedding(V, D), nn.Embedding(2 * N, D); s.n = nn.ModuleList(nn.LayerNorm(D) for _ in range(2)); s.a = nn.ModuleList(Attn(D, H, bug) for _ in range(2)); s.o = nn.Linear(D, V)
    def forward(s, t):
        x = s.e(t) + s.p(torch.arange(t.shape[1]))
        for n, a in zip(s.n, s.a): x = x + a(n(x))
        return s.o(x)
def run(bug, chance, steps=500):
    torch.manual_seed(0); g = torch.Generator().manual_seed(0); m = Model(bug); o = torch.optim.AdamW(m.parameters(), 3e-3); log = []
    for _ in range(steps): t = data(64, g, chance); L = F.cross_entropy(m(t[:, :-1])[:, N - 1:].reshape(-1, V), t[:, N:].reshape(-1)); o.zero_grad(); L.backward(); o.step(); log.append(L.item())
    with torch.no_grad():
        t = data(500, g); s = t[:, :N].clone()
        for _ in range(N): s = torch.cat([s, m(s)[:, -1:].argmax(-1)], 1)          # really writing on: there's no future to look at
        return sum(log[-20:]) / 20, (s[:, N:] == t[:, N:]).float().mean().item()
if __name__ == "__main__":
    print(f"{'':20}| repeating: loss, really written on | pure chance: loss (honest: {torch.log(torch.tensor(float(V))):.2f})")
    for b in (None, "view", "no √d", "mask upside down", "mask with 0", "mask after softmax", "wrong axis"): l, a = run(b, False); c, _ = run(b, True); print(f"{b or '(right)':20}|{l:16.2f}{a:19.0%} |{c:14.2f}{'   ← looks into the future' if c < 2.9 else ''}")
