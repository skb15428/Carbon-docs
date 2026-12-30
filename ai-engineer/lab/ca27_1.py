# Purpose: two billion people, a hundred million films: first find a few hundred that could fit. Two towers (one for viewers, one for films), and beside it other sources. Which way finds how many of the films the viewer watches next, and does it only ever find the well-known ones?
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F, time
from tube import World
torch.manual_seed(0); torch.set_num_threads(2); W = World(); r = np.random.default_rng(1)
def history(n=24):          # what each has watched so far: well-known ones are met more often
    H = np.zeros((W.nu, n), int); q = W.known / W.known.sum()
    for u in range(W.nu): C = r.choice(W.ni, 1500, replace=False, p=q); H[u] = C[np.argsort(-(np.log(W.p_click(u, C) * W.part(u, C)) + r.gumbel(size=1500) * .55))[:n]]; r.shuffle(H[u])
    return H
class Towers(nn.Module):
    def __init__(s, d=32, ids=True, look=True): super().__init__(); s.ids, s.look = ids, look; s.E = nn.Embedding(W.ni, d); nn.init.normal_(s.E.weight, std=.05); s.c = nn.Linear(24, d); s.u = nn.Sequential(nn.Linear(d, 64), nn.ReLU(), nn.Linear(64, d)); s.X = torch.tensor(W.seen, dtype=torch.float32)
    def film(s, i): return F.normalize((s.E(i) if s.ids else 0) + (s.c(s.X[i]) if s.look else 0), dim=-1)
    def viewer(s, H, without=None): x = s.film(H).sum(1) - (0 if without is None else without); x = x / (H.shape[1] - (without is not None)); return F.normalize(x + s.u(x), dim=-1)
def train(H, fair=True, steps=700, **k):
    m = Towers(**k); o = torch.optim.Adam(m.parameters(), 3e-3); n = H.shape[1]; H = torch.tensor(H); often = torch.bincount(H.flatten(), minlength=W.ni).float() + 1; lq = torch.log(often / often.sum())
    for _ in range(steps):
        u = torch.randint(W.nu, (512,)); j = torch.randint(n, (512,)); y = H[u, j]; f = m.film(y); S = m.viewer(H[u], f) @ f.T / .07          # the others' films in the batch are the wrong answers
        if fair: S = S - lq[y]          # well-known ones appear as a wrong answer more often: calculate that out
        S = S.masked_fill((y[None] == y[:, None]) & ~torch.eye(512, dtype=bool), -1e9); o.zero_grad(); F.cross_entropy(S, torch.arange(512)).backward(); o.step()
    return m
if __name__ == "__main__":
    A = history(); past, nxt = A[:, :18], A[:, 18:]; pop = np.bincount(past.ravel(), minlength=W.ni); top = pop.argsort()[::-1]; rare = pop <= np.median(pop)
    def score(L): hit = np.mean([len(set(l) & set(n)) / 6 for l, n in zip(L, nxt)]); R = [len(set(l) & set(n[rare[n]])) / rare[n].sum() for l, n in zip(L, nxt) if rare[n].any()]; return hit, np.mean(R), len(set(np.concatenate(L)))
    def show(n, L): a, b, c = score(L); print(f"{n:42}| {a:5.1%} | {b:15.1%} | {c:,}")
    def drop(S): S[np.arange(W.nu)[:, None], past] = -9e9; return np.argsort(-S, 1)
    print("200 suggestions out of 6,000 films                   how many of the next six are among them\nway                                       | all   | little known ones | different films"); show("the 200 best known", [top[:200]] * W.nu); X = {}
    for n, k in (("two towers, well-known ones as they come", dict(fair=False)), ("  their frequency calculated out", dict()), ("  only what can be seen of the film", dict(ids=False)), ("  only the number of the film", dict(look=False))):
        t = time.time(); m = train(past, **k)
        with torch.no_grad(): X[n] = drop((m.viewer(torch.tensor(past)) @ m.film(torch.arange(W.ni)).T).numpy()); show(n, [l[:200] for l in X[n]])
    B, C = X["  only the number of the film"], X["  only what can be seen of the film"]; show("two sources: by number and by look, in turn", [list(dict.fromkeys(np.c_[b[:200], c[:200]].ravel()))[:200] for b, c in zip(B, C)])
    print(f"\na hundred million films × 32 numbers in one byte each = 3.2 GB; the film tower runs once per film, the viewer tower with every request")
