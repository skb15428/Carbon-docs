# Purpose: softmax and cross-entropy that also work with large numbers. Where exactly the simple version breaks, what 32 and 16 bits change, and the gradient, which is surprisingly simple.
import numpy as np
def softmax_naive(z): e = np.exp(z); return e / e.sum(-1, keepdims=True)
def log_softmax(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))          # take the largest off first: then every power is at most 1
def softmax(z): return np.exp(log_softmax(z))
def cross_entropy(z, y): return -log_softmax(z)[np.arange(len(y)), y].mean()
def gradient(z, y): p = softmax(z); p[np.arange(len(y)), y] -= 1; return p / len(y)          # what it says minus what's right
if __name__ == "__main__":
    import torch
    np.seterr(all="ignore"); print("scores               simple                     largest one taken off first")
    for z in ([2., 1., 0.], [90., 89., 0.], [1000., 999., 0.], [-1000., -1001., -1002.]): z = np.array(z, np.float32); print(f"{str(z.astype(int)):21}{str(np.round(softmax_naive(z), 3)):27}{np.round(softmax(z), 3)}")
    print("\nfrom which score on does the simple one break?")
    for t in (np.float16, np.float32, np.float64): z = next(z for z in range(1, 2000) if not np.isfinite(np.exp(t(z)))); print(f"   {t.__name__:8} exp({z}) = inf; the smallest probability before it becomes 0: about {np.nextafter(t(0), t(1)):.0e}")
    z = np.array([[60., -60., 0.]], np.float32); print(f"\nthe right one has a score of −60, another one 60: log(softmax) = {np.log(softmax(z))[0, 1]:.1f}, log_softmax = {log_softmax(z)[0, 1]:.1f}")
    r = np.random.default_rng(0); z = r.normal(0, 30, (64, 1000)); y = r.integers(0, 1000, 64); t = torch.tensor(z, requires_grad=True); L = torch.nn.functional.cross_entropy(t, torch.tensor(y)); L.backward(); print(f"\n64 × 1,000 scores against PyTorch: loss {cross_entropy(z, y):.6f} and {L.item():.6f}, largest difference of the gradient {np.abs(gradient(z, y) - t.grad.numpy()).max():.0e}")
    print(f"loss before any learning with 1,000 answers: ln 1,000 = {np.log(1000):.2f}; all scores equal: {cross_entropy(np.zeros((5, 1000)), np.arange(5)):.2f}"); wrong = np.random.default_rng(1).normal(size=(4, 3)); print("softmax along the wrong axis: the rows add up to", np.round((np.exp(wrong) / np.exp(wrong).sum(0)).sum(1), 2), "instead of 1")
