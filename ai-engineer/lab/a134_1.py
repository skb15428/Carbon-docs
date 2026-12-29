# Purpose: where does the memory go while training? We weigh it during one real step of our small model: weights, gradients, Adam's two averages and the notes that the way back needs. What grows when the group of examples gets larger?
import torch, torch.nn.functional as F
from tune import CTX, Net, corpus
MB = 1e6
def step(m, o, B):          # one training step; every table that PyTorch keeps for the way back is weighed once
    seen, notes = set(), 0; own = {p.untyped_storage().data_ptr() for p in m.parameters()}; x = corpus()[1]; b = torch.stack([x[i * 200:i * 200 + CTX + 1] for i in range(B)])
    def weigh(t):
        nonlocal notes; s = t.untyped_storage()
        if s.data_ptr() not in seen | own: seen.add(s.data_ptr()); notes += s.nbytes()
        return t
    with torch.autograd.graph.saved_tensors_hooks(weigh, lambda t: t): l = F.cross_entropy(m(b[:, :-1]).flatten(0, 1), b[:, 1:].flatten())
    l.backward(); o.step(); return notes
if __name__ == "__main__":
    m = Net(); o = torch.optim.AdamW(m.parameters(), 1e-4); w = sum(p.numel() * 4 for p in m.parameters()); print(f"{'examples at once':17}| weights | gradients | Adam | notes for the way back | together (MB)")
    for B in (1, 8, 32): n = step(m, o, B); g = sum(p.grad.numel() * 4 for p in m.parameters() if p.grad is not None); a = sum(t.numel() * 4 for s in o.state.values() for t in s.values() if torch.is_tensor(t) and t.numel() > 1); print(f"{B:16} | {w / MB:7.1f} | {g / MB:9.1f} | {a / MB:4.1f} | {n / MB:22.1f} | {(w + g + a + n) / MB:.0f}"); o.zero_grad()
    print("\nthe three fixed parts together: 4 × the weights (32 bits); the notes grow with every example and every token")
    d, L, T = 4096, 32, 2048; print(f"calculated for 8 billion weights with 16 bits, Adam with 32: weights 16 GB, gradients 16, Adam 64, notes per text of {T} tokens about {L * T * (d * 2 * 9 + 14336 * 2 * 3) / 1e9:.0f} GB → that's why one card isn't enough")
