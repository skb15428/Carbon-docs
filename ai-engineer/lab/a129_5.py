# Purpose: melt the addition into the weights, or keep it separate? The same answers? How fast? Does the original come back when you take it out again? And what happens if you melt it in and then round everything to 4 bits?
import copy, os, time, torch
from tune import TEST, keep, score, tuned
def merge(m, sign=1):
    with torch.no_grad(): [t.w.add_(sign * t.k * t.B @ t.A) for t in m.tables()]
    return m
def bare(m): [setattr(t, "A", None) for t in m.tables()]; return m
def round4(w): s = w.abs().amax(1, keepdim=True) / 7; return (w / s).round().clamp(-8, 7) * s
if __name__ == "__main__":
    get = lambda: keep("lora-lr0.01", lambda: tuned(lr=1e-2, how="lora", rank=8)); sep, one = get(), bare(merge(get())); P = [q for q, _ in TEST]
    def clock(m): t = time.time(); s = score(m, TEST); return s, time.time() - t
    clock(sep); (a, ta), (b, tb) = clock(sep), clock(one); print(f"separate: {a['all']:.0%} of the tickets right, {ta:.1f} s for 100 | melted in: {b['all']:.0%}, {tb:.1f} s | same answers: {sum(x == y for x, y in zip(a['out'], b['out']))} of 100")
    back = get(); w0 = [t.w.clone() for t in back.tables()]; [(merge(back), merge(back, -1)) for _ in range(100)]; print(f"melted in and taken out 100 times: weights off by at most {max(float((t.w - w).abs().max()) for t, w in zip(back.tables(), w0)):.1e} (float32)")
    half = [w.half() for w in w0]; D = [(t.k * t.B @ t.A).detach().half() for t in back.tables()]; h = [w.clone() for w in half]
    for _ in range(100): h = [(x + d) - d for x, d in zip(h, D)]
    print(f"the same with 16-bit numbers: off by up to {max(float((x - y).abs().max()) for x, y in zip(h, half)):.1e} → always keep the original")
    q1, q2 = copy.deepcopy(one), get()
    with torch.no_grad(): [t.w.copy_(round4(t.w)) for t in q1.tables()]; [t.w.copy_(round4(t.w)) for t in q2.tables()]
    print(f"\nmelted in, then everything to 4 bits: {score(q1, TEST)['all']:.0%} | base model to 4 bits, addition stays exact: {score(q2, TEST)['all']:.0%} | without rounding {a['all']:.0%}")
    n = lambda x: sum(p.numel() for p in x) * 4 / 1e6; print(f"sizes: whole model {n(one.parameters()):.1f} MB, addition alone {n([p for t in sep.tables() for p in (t.A, t.B)]):.2f} MB; for 50 customers {50 * n(one.parameters()):.0f} MB or {n(one.parameters()) + 50 * n([p for t in sep.tables() for p in (t.A, t.B)]):.0f} MB")
