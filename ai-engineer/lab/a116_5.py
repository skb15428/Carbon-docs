# Purpose: four customers on one model: can one get at another one's things? Three tests with the real additions: Kite's secret with foreign additions, one wrong number in the program, and a shared cache of beginnings.
import torch, torch.nn.functional as F
from adapters import CUST, corpus, data, loaded, right, write
if __name__ == "__main__":
    M = loaded(); print("“Partner code:” → what comes next?"); [print(f"  {n:22} {write(M, w, 'Partner code:', 6)!r}") for n, w in [("base model", -1)] + [(f"addition of {c}", i) for i, c in enumerate(CUST)]]
    print("\na mistake in the program: milo's request gets number 0 instead of 1\n  milo asks for a table and gets:", repr(write(M, 0, "SELECT", 14)), f"\n  milo's texts, next token right: {right(M, 1, 'milo'):.0%} → {right(M, 0, 'milo'):.0%}")
    x = data("kite", 60, 7)[None, :64]          # and the cache? Do the thoughts about the same beginning differ between two additions?
    with torch.no_grad(): H = {}; h = [M.m.L[2].register_forward_hook(lambda m, i, o: H.__setitem__("x", o))]; a = (M(x, [0]), H["x"])[1]; b = (M(x, [1]), H["x"])[1]; z = (M(x, [-1]), H["x"])[1]; h[0].remove()
    print(f"\nthe same beginning, thoughts after layer 3: similarity kite ↔ milo {F.cosine_similarity(a, b, -1).mean():.2f}, kite ↔ base {F.cosine_similarity(a, z, -1).mean():.2f}, kite ↔ kite 1.00\nso notes of one addition are useless for another: the name of the addition belongs in the cache key")
    import hashlib; key = lambda ad, ids: hashlib.sha256(repr((ad, tuple(ids))).encode()).hexdigest()[:10]; ids = x[0, :16].tolist(); print("  key without addition:", key(None, ids), "=", key(None, ids), " with:", key("kite", ids), "≠", key("milo", ids))
