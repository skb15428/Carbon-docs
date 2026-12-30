# Purpose: step 3: positions. A new word that's looked at by itself would always think it's word 0. Rotary positions, once right and once with this mistake, and what it does to the answers.
import torch
from b5_1 import GQA
from b5_2 import Shelf
def angles(pos, d, base=10_000.): f = pos[..., None].float() * base ** (-torch.arange(0, d, 2) / d); return f.cos(), f.sin()          # pos: (T,) or (B, T)
def turn(x, cs): c, s = ((t if t.dim() == 2 else t[:, None]).to(x.dtype) for t in cs); a, b = x[..., ::2], x[..., 1::2]; return torch.stack([a * c - b * s, a * s + b * c], -1).flatten(-2)          # turn pairs of numbers by position × speed
class RoGQA(GQA):
    def forward(s, x, shelf=None, wrong=False):
        T = x.shape[1]; old = shelf.n if shelf else 0; pos = torch.arange(T) + (0 if wrong else old); q, k, v = s.heads(x); cs = angles(pos, s.d); q, k = turn(q, cs), turn(k, cs)          # turn BEFORE storing: then the old ones never have to be touched again
        if shelf: k, v = shelf.add(k, v)
        return s.look(q, k, v, torch.ones(T, old + T, dtype=torch.bool).tril(old))
if __name__ == "__main__":
    torch.manual_seed(0); m = RoGQA(64, 4, 2).eval(); x = torch.randn(1, 40, 64)
    with torch.no_grad():
        q, k = torch.randn(16), torch.randn(16); s = lambda a, b: float(turn(q, angles(torch.tensor([a]), 16))[0] @ turn(k, angles(torch.tensor([b]), 16))[0]); print(f"the score only depends on the distance: places 5 and 3: {s(5, 3):.4f}, places 1005 and 1003: {s(1005, 1003):.4f}, places 5 and 4: {s(5, 4):.4f}")
        full = m(x)
        for w in (False, True):
            c = Shelf(1, 2, 40, 16); out = [m(x[:, :30], c, w)] + [m(x[:, t:t + 1], c, w) for t in range(30, 40)]; d = (torch.cat(out, 1) - full).abs().amax((0, 2)); print(f"{'every new word is “place 0”' if w else 'place = number of words known':30}: largest difference in the question {d[:30].max():.0e}, in what's written {d[30:].max():.0e}")
    print("\nthe question's right even with the mistake: whoever only compares the first answer sees nothing")
