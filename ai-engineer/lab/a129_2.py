# Purpose: LoRA by hand. A table W stays as it is; two thin tables A and B are put next to it. We calculate one example with small numbers, check that nothing changes at the start, and count what has to be learnt.
import torch, torch.nn as nn
class LoRA(nn.Module):
    def __init__(s, lin, r, alpha): super().__init__(); s.lin = lin.requires_grad_(False); s.A, s.B, s.k = nn.Parameter(torch.randn(r, lin.in_features) / lin.in_features ** .5), nn.Parameter(torch.zeros(lin.out_features, r)), alpha / r
    def forward(s, x): return s.lin(x) + s.k * (x @ s.A.T) @ s.B.T          # small to thin, thin to large: B·A is never written out
    def merged(s): m = nn.Linear(s.lin.in_features, s.lin.out_features, bias=s.lin.bias is not None).requires_grad_(False); m.weight.copy_(s.lin.weight + s.k * s.B @ s.A); s.lin.bias is not None and m.bias.copy_(s.lin.bias); return m
if __name__ == "__main__":
    W, A, B = torch.tensor([[2., 0., 1.], [1., 3., 0.]]), torch.tensor([[1., -1., 0.]]), torch.tensor([[.5], [2.]]); x = torch.tensor([4., 1., 2.])
    print("W·x =", (W @ x).tolist(), "  A·x =", (A @ x).tolist(), "  B·(A·x) =", (B @ (A @ x)).tolist(), "  together", (W @ x + B @ (A @ x)).tolist(), "\nwritten out, B·A =", (B @ A).tolist(), "→ (W + B·A)·x =", ((W + B @ A) @ x).tolist())
    torch.manual_seed(0); lin = nn.Linear(4096, 4096, bias=False); L = LoRA(lin, 16, 32); v = torch.randn(1, 4096); print("\na table of 4,096 × 4,096: largest difference at the start:", float((L(v) - lin(v)).detach().abs().max()))
    print(f"weights in the table {lin.weight.numel():,}, to be learnt with rank 16: {L.A.numel() + L.B.numel():,} = {(L.A.numel() + L.B.numel()) / lin.weight.numel():.2%}")
    y = L(v).sum(); y.backward(); print("first step: B is pushed", bool(L.B.grad.abs().sum() > 0), "| A is pushed", bool(L.A.grad.abs().sum() > 0), "(because B is still 0) | W is pushed", lin.weight.grad is not None)
    with torch.no_grad(): L.B.normal_(0, .01); print("after merging the largest difference is", f"{float((L.merged()(v) - L(v)).abs().max()):.1e}")
