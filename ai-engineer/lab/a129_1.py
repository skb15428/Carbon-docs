# Purpose: why can a big change be written down so small? We fine-tune ALL 2.2 million weights, subtract the original and look at what changed: how much of it is in the few strongest directions, and how good is the model if we keep only those?
import torch
from tune import NEW, PARTS, TEST, Net, keep, score, tuned
def changes(m, base): return [a.w.detach() - b.w.detach() for a, b in zip(m.tables(), base.tables())]
def cut(D, k): U, S, V = torch.linalg.svd(D, full_matrices=False); return U[:, :k] * S[:k] @ V[:k]
def share(D, k): s = torch.linalg.svdvals(D) ** 2; return float(s[:k].sum() / s.sum())          # how much of the change is in the k strongest directions
if __name__ == "__main__":
    base, m = Net(), keep("full-800st", lambda: tuned(steps=800)); D = changes(m, base); g = torch.Generator().manual_seed(0); R = [torch.randn(d.shape, generator=g) for d in D]
    print(f"{len(D)} tables, on average changed by {sum(float(d.norm() / b.w.norm()) for d, b in zip(D, base.tables())) / len(D):.0%} of their size\n\ndirections kept | part of the change | the same with random numbers | numbers stored | tickets right | fields"); full = sum(d.numel() for d in D)
    for k in (1, 4, 8, 16, 32, 64, 192):
        n = keep("full-800st", None)          # everything that isn't a table (word list, norms) stays as trained
        with torch.no_grad(): [t.w.copy_(b.w + cut(d, k)) for t, b, d in zip(n.tables(), base.tables(), D)]
        s = score(n, TEST); print(f"{k:15} | {sum(share(d, k) for d in D) / len(D):18.0%} | {sum(share(d, k) for d in R) / len(R):28.0%} | {min(1, sum(k * sum(d.shape) for d in D) / full):14.0%} | {s['all']:13.0%} | {s['field']:.0%}", flush=True)
