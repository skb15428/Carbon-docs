# Purpose: giving eyes to a language model that has none. A small language model learns questions and answers from text only. Then it's frozen, the picture encoder too, and only a thin layer in between is trained: the projector. That's how LLaVA and most vision-language models began.
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from a98_1 import ViT, data, right, train as fit
from pics import COLOURS, SHAPES, one, tensor
torch.manual_seed(0); torch.set_num_threads(2); V = ["", "seen:", "colour?", "shape?", "both?", ".", *COLOURS, *SHAPES]; ID = {w: i for i, w in enumerate(V)}; code = lambda t: [ID[w] for w in t.split()]
class LM(nn.Module):          # a tiny language model: words in, next word out
    def __init__(s, d=96): super().__init__(); s.e = nn.Embedding(len(V), d); s.p = nn.Parameter(torch.randn(1, 24, d) * .02); s.body = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, 4, 2 * d, 0., batch_first=True, norm_first=True), 2, enable_nested_tensor=False); s.out = nn.Linear(d, len(V))
    def run(s, x): n = x.shape[1]; return s.out(s.body(x + s.p[:, :n], mask=nn.Transformer.generate_square_subsequent_mask(n), is_causal=True))
QA = [("colour?", lambda c, s: c), ("shape?", lambda c, s: s)]
def texts(r, n):          # "seen: red circle . colour? red": the description stands where the picture will stand later
    out = []
    for _ in range(n): c, s = list(COLOURS)[r.integers(4)], SHAPES[r.integers(4)]; q, f = QA[r.integers(2)]; a, b = (c, s) if r.random() < .5 else (s, c); out.append(code(f"seen: {a} {b} {q} {f(c, s)}"))
    return torch.tensor(out)
if __name__ == "__main__":
    r = np.random.default_rng(0); lm = LM(); o = torch.optim.AdamW(lm.parameters(), 2e-3)
    for _ in range(500): t = texts(r, 128); z = lm.run(lm.e(t))[:, 3]; F.cross_entropy(z, t[:, 4]).backward(); o.step(); o.zero_grad()
    t = texts(r, 1000); print(f"language model, questions about a described thing:  {(lm.run(lm.e(t))[:, 3].argmax(1) == t[:, 4]).float().mean():.0%} right")
    X, Y = data(6000, 0); eye = fit(ViT(8), X, Y).eval(); print(f"picture encoder, trained separately:                {right(eye, *data(1000, 1)):.0%} right")
    for p in [*lm.parameters(), *eye.parameters()]: p.requires_grad = False
    proj = nn.Sequential(nn.Linear(64, 96), nn.GELU(), nn.Linear(96, 2 * 96)); count = lambda m: sum(p.numel() for p in m.parameters())          # one picture becomes 2 “words” for the language model
    def ask(x, q): b = len(x); pic = proj(eye.tokens(x).mean(1)).view(b, 2, 96); return lm.run(torch.cat([lm.e(torch.full((b, 1), ID["seen:"])), pic, lm.e(q[:, None])], 1))[:, 3]
    def quiz(n, seed): r = np.random.default_rng(seed); I = [one(r) for _ in range(n)]; k = r.integers(0, 2, n); return tensor([i for i, *_ in I]), torch.tensor([ID[QA[j][0]] for j in k]), torch.tensor([ID[QA[j][1](c, s)] for j, (_, s, c) in zip(k, I)])
    x, q, a = quiz(1000, 7); print(f"\nprojector untrained:  {(ask(x, q).argmax(1) == a).float().mean():.0%} right on questions about pictures"); o = torch.optim.AdamW(proj.parameters(), 2e-3); X, Q, A = quiz(4000, 8)
    for i in range(1, 401):
        j = torch.randint(0, 4000, (128,)); F.cross_entropy(ask(X[j], Q[j]), A[j]).backward(); o.step(); o.zero_grad()
        if i in (50, 400): print(f"after {i:3} steps:      {(ask(x, q).argmax(1) == a).float().mean():.0%}")
    print(f"trained: {count(proj):,} numbers of {count(proj) + count(lm) + count(eye):,} = {count(proj) / (count(proj) + count(lm) + count(eye)):.0%}; language model and picture encoder haven't changed")
