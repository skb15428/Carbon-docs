# Purpose: step 2: split into heads and put them together again. Two ways that give the same shape, and only one is right. No error message helps you here.
import torch
from b4_1 import attention, causal
def split(x, H): B, T, D = x.shape; return x.view(B, T, H, D // H).transpose(1, 2)          # (B, T, D) → (B, T, H, d) → (B, H, T, d)
def join(x): B, H, T, d = x.shape; return x.transpose(1, 2).reshape(B, T, H * d)
def split_wrong(x, H): B, T, D = x.shape; return x.view(B, H, T, D // H)          # the same shape! but the numbers of different words are mixed up
if __name__ == "__main__":
    B, T, D, H = 1, 4, 6, 2; x = torch.arange(1, T + 1).view(1, T, 1) * 100 + torch.arange(D).view(1, 1, D); print("4 words with 6 numbers each; word 1 is 100 to 105, word 2 is 200 to 205 …")
    for n, f in (("right", split), ("wrong", split_wrong)): h = f(x, H); print(f"\n{n}: shape {tuple(h.shape)}"); [print(f"   head {i + 1}: " + "   ".join(str(r.tolist()) for r in h[0, i])) for i in range(H)]
    x = torch.randn(2, 10, 32); assert torch.equal(join(split(x, 4)), x); print("\nsplit, join: the same again:", torch.equal(join(split(x, 4)), x), "| with the wrong one, joined the wrong way back:", torch.equal(split_wrong(x, 4).reshape(2, 10, 32), x), "← this test doesn't notice it")
    z = x.clone(); z[:, 0] += 5.; f = lambda s, j, x: j(attention(s(x, 4), s(x, 4), s(x, 4), causal(10))[0])
    for n, s, j in (("right", split, join), ("wrong", split_wrong, lambda h: h.reshape(2, 10, 32))): d = (f(s, j, x) - f(s, j, z)).abs().amax((0, 2)); print(f"{n}: word 1 changed. Words whose output changes: {[i + 1 for i in (d > 1e-6).nonzero()[:, 0].tolist()]}")
    try: torch.randn(2, 4, 10, 8).transpose(1, 2).view(2, 10, 32)
    except RuntimeError as e: print("\njoin with view:", str(e).split(".")[0], "\n→ this error is a friend: somebody forgot that the numbers lie in another order. reshape copies them")
