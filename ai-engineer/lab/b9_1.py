# Purpose: a LoRA layer by hand: the original weights stay as they are, and two small matrices A and B learn a correction. It starts as an exact copy of the layer, with 3% of its numbers.
import math, torch
from torch import nn

class LoRA(nn.Module):
    """y = W x + (alpha / r) · B (A x). W is frozen; only A (r × in) and B (out × r) learn."""
    def __init__(s, base: nn.Linear, r=4, alpha=None):
        super().__init__(); s.base, s.r = base, r; s.scale = (alpha or 2 * r) / r          # many set alpha to twice the rank
        s.A = nn.Parameter(torch.randn(r, base.in_features) / math.sqrt(base.in_features))   # small random
        s.B = nn.Parameter(torch.zeros(base.out_features, r))                             # zero: the correction starts at nothing
        s.merged = False
    def forward(s, x):
        y = s.base(x)
        return y if s.merged else y + s.scale * (x @ s.A.T) @ s.B.T
    def merge(s):                                                                         # fold the correction into W: no extra work when answering
        with torch.no_grad(): s.base.weight += s.scale * s.B @ s.A
        s.merged = True
    def unmerge(s):
        with torch.no_grad(): s.base.weight -= s.scale * s.B @ s.A
        s.merged = False

def wrap(model, r=4, names=("q", "kv", "o")):
    """Swap every attention layer called q, kv or o for a LoRA copy of itself."""
    for block in model.blocks:
        for n in names: setattr(block.att, n, LoRA(getattr(block.att, n), r))
    return model

if __name__ == "__main__":
    torch.manual_seed(0); base = nn.Linear(256, 256, bias=False); layer = LoRA(base, r=4); x = torch.randn(8, 256)
    print(f"weights of the layer: {base.weight.numel():,}; A and B together: {layer.A.numel() + layer.B.numel():,} ({(layer.A.numel() + layer.B.numel()) / base.weight.numel():.1%})")
    print(f"at the start the LoRA layer gives exactly the old answer: {torch.equal(layer(x), base(x))}")
    with torch.no_grad(): layer.B.normal_(0, .02)
    print(f"once B has learned something, the answer moves by {(layer(x) - base(x)).abs().max():.4f}, and the correction B·A has rank {torch.linalg.matrix_rank(layer.B @ layer.A)}")
    for r in (1, 4, 16, 64): print(f"  rank {r:2}: {r * 512:6,} numbers to learn instead of 65,536")
