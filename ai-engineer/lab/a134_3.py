# Purpose: a large group with little memory: calculate four small ones, add up the gradients, then take one step. When is that exactly the same, and which two mistakes does almost everybody make once?
import torch, torch.nn.functional as F
from tune import Net, batch, make
def grad(m, parts, how):          # how: how the small groups' losses are put together
    m.zero_grad(); n = [int((y != -100).sum()) for _, y in parts]
    for (x, y), k in zip(parts, n):
        s = F.cross_entropy(m(x).flatten(0, 1), y.flatten(), ignore_index=-100, reduction="sum"); (s / sum(n) if how == "per token" else s / k / len(parts) if how == "average of averages" else s / k).backward()
    return torch.cat([p.grad.flatten() for p in m.parameters()])
if __name__ == "__main__":
    m, P = Net(), make(16, 1); P = [(q, a) for q, a in P[:12]] + [(q, '{"name": "Asha"}') for q, _ in P[12:]]          # the last four have very short answers
    big = grad(m, [batch(P)], "per token"); parts = [batch(P[i:i + 4]) for i in range(0, 16, 4)]; print("answer tokens in the four small groups:", [int((y != -100).sum()) for _, y in parts], "\n\nfour groups of 4 instead of one of 16 | direction the same (1 = exactly) | length of the step")
    for n in ("per token", "average of averages", "forgot to divide"): g = grad(m, parts, n); print(f"{n:37} | {float(F.cosine_similarity(g, big, dim=0)):31.4f} | {float(g.norm() / big.norm()):.2f} ×")
    print("\nmemory: only one small group's notes at a time; time: the same number of examples, so the same")
