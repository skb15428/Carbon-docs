# Purpose: step 5: several customers with questions of different length in one batch. Filler on the left, places counted per customer, and the test: everyone gets the answer he'd have got alone. With a real small model whose weights are random.
import torch
from torch import nn
from b5_2 import Shelf
from b5_3 import RoGQA, angles, turn
class Layer(RoGQA):
    def forward(s, x, pos, seen, shelf=None):          # pos: (B, T) places; seen: (B, S) which words are real
        T = x.shape[1]; old = shelf.n if shelf else 0; q, k, v = s.heads(x); cs = angles(pos, s.d); q, k = turn(q, cs), turn(k, cs)
        if shelf: k, v = shelf.add(k, v)
        M = torch.ones(T, old + T, dtype=torch.bool).tril(old)[None, None] & seen[:, None, None]; M = M | torch.eye(T, old + T, dtype=torch.bool).roll(old, 1)[None, None]; return s.look(q, k, v, M)          # everyone may see himself: otherwise a filler word sees nothing = nan
class LM(nn.Module):
    def __init__(s, V=50, D=64, L=2, table=False): super().__init__(); s.e = nn.Embedding(V, D); s.p = nn.Embedding(64, D) if table else None; s.l = nn.ModuleList(Layer(D, 4, 2) for _ in range(L)); s.n = nn.ModuleList(nn.LayerNorm(D) for _ in range(L)); s.o = nn.Linear(D, V, bias=False)
    def forward(s, t, pos, seen, C=None):
        x = s.e(t) + (s.p(pos) if s.p else 0)          # with a learned table of places, as in GPT-2, or only rotary
        for i, (l, n) in enumerate(zip(s.l, s.n)): x = x + l(n(x), pos, seen, C[i] if C else None)
        return s.o(x)
@torch.no_grad()
def write(m, prompts, n, side="left", per_customer=True):
    B, S = len(prompts), max(map(len, prompts)); t = torch.zeros(B, S, dtype=torch.long); seen = torch.zeros(B, S, dtype=torch.bool)
    for i, p in enumerate(prompts): a = S - len(p) if side == "left" else 0; t[i, a:a + len(p)] = torch.tensor(p); seen[i, a:a + len(p)] = True
    pos = (seen.cumsum(1) - 1).clamp(min=0) if per_customer else torch.arange(S).expand(B, S); C = [Shelf(B, 2, S + n, 16) for _ in m.l]; out = []; z = m(t, pos, seen, C)[:, -1]
    for _ in range(n): w = z.argmax(-1); out.append(w); seen = torch.cat([seen, torch.ones(B, 1, dtype=torch.bool)], 1); pos = pos[:, -1:] + 1; z = m(w[:, None], pos, seen, C)[:, -1]
    return torch.stack(out, 1).tolist()
if __name__ == "__main__":
    g = torch.Generator().manual_seed(0); P = [torch.randint(0, 50, (n,), generator=g).tolist() for n in (3, 11, 7, 20, 5, 16)]; print("six customers, questions with 3 to 20 words, 12 words written each. Same as alone?")
    for table in (False, True):
        torch.manual_seed(3); m = LM(table=table).eval(); alone = [write(m, [p], 12)[0] for p in P]; print("with a learned table of places:" if table else "with rotary places:")
        for name, a in (("filler left, places per customer", {}), ("filler left, places not adjusted", dict(per_customer=False)), ("filler right, last column taken", dict(side="right"))): r = write(m, P, 12, **a); print(f"   {name:36}", " ".join("yes" if x == y else "NO " for x, y in zip(r, alone)))
    n = [len(p) for p in P]; print(f"\nwasted on filler: {1 - sum(n) / (max(n) * len(n)):.0%} of the calculating while reading")
