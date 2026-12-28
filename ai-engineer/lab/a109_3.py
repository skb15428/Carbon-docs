# Purpose: rounding cleverly. GPTQ: round column by column and let the columns that come later make up for the mistake. AWQ: columns through which a lot flows are made larger before rounding, so that they're hit more exactly. Both look at real texts for it. Compared with plain rounding at 4 and 3 bits, one scale per row.
import torch
from quant import NAMES, Bert, round_to, shop_test
def inputs(m, texts):          # what flows into each table: X'X (which inputs go together) and the mean size of each input
    H, A = {}, {}
    def watch(l, n, x): H[l, n] = H.get((l, n), 0) + x.T @ x; A[l, n] = A.get((l, n), 0) + x.abs().mean(0)
    for i in range(0, len(texts), 16): m(texts[i:i + 16], watch=watch)
    return H, A
def gptq(W, H, bits, damp=.01):
    W = W.clone(); n = W.shape[1]; H = H + damp * H.diagonal().mean() * torch.eye(n); top = 2 ** (bits - 1) - 1; k = W.abs().amax(1, keepdim=True) / top; order = H.diagonal().argsort(descending=True); W, H = W[:, order], H[order][:, order]          # the most important columns first
    U = torch.linalg.cholesky(torch.cholesky_inverse(torch.linalg.cholesky(H)), upper=True); Q = torch.zeros_like(W)
    for i in range(n): w = W[:, i:i + 1]; q = (w / k).round().clamp(-top - 1, top) * k; Q[:, i:i + 1] = q; W[:, i + 1:] -= (w - q) / U[i, i] @ U[i:i + 1, i + 1:]          # the mistake of this column is passed on to the following ones, by how much they go together
    return Q[:, order.argsort()]
def awq(W, H, act, bits):
    best = None
    for a in (0., .25, .5, .75, 1.):          # how strongly to stretch: tried out, the smallest mistake on the real texts wins
        s = (act / act.mean()).clamp(min=1e-3) ** a; Q = round_to(W * s, bits, 0) / s; D = Q - W; e = float(((D @ H) * D).sum())
        if best is None or e < best[0]: best = (e, Q)
    return best[1]
def mistake(W, Q, H): D = Q - W; return float((((D @ H) * D).sum() / ((W @ H) * W).sum()) ** .5)          # how far off is the output of the table, relatively
def texts(): from shop import Q, passages; return [f"{h}\n{t}" for _, _, h, t in passages()] + ["Represent this sentence for searching relevant passages: " + q[0] for q in Q[:30]]          # the passages and 30 of the questions
if __name__ == "__main__":
    m = Bert(); H, A = inputs(m, texts()); print("bits | way                     | output of a table is off by | similar to the original | first place of 55")
    for b in (4, 3):
        for n, f in (("plain rounding", lambda k: round_to(m.W[k], b, 0)), ("AWQ (stretch first)", lambda k: awq(m.W[k], H[k], A[k], b)), ("GPTQ (make up for it)", lambda k: gptq(m.W[k], H[k], b))): Q = {k: f(k) for k in m.W}; r = shop_test(m, Q); print(f"{b:4} | {n:23} | {sum(mistake(m.W[k], Q[k], H[k]) for k in Q) / len(Q):27.1%} | {r['same']:23.3f} | {r['first']}")
    k = (3, "up"); D = lambda Q: float((Q - m.W[k]).square().mean() ** .5); print(f"\none table, 3 bits: distance of the numbers from the original: plain {D(round_to(m.W[k], 3, 0)):.4f}, GPTQ {D(gptq(m.W[k], H[k], 3)):.4f}; mistake at the output: {mistake(m.W[k], round_to(m.W[k], 3, 0), H[k]):.1%}, {mistake(m.W[k], gptq(m.W[k], H[k], 3), H[k]):.1%}. GPTQ's numbers are further away, but the result is closer")
