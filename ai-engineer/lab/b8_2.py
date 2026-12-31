# Purpose: beam search by hand: keep the best few unfinished answers at every step instead of one. What it finds that greedy misses, why it likes short answers, and what a length penalty changes.
import numpy as np, torch
from b8_1 import load, tok, END, show, repeats

@torch.no_grad()
def beam(m, ids, width, n=40, alpha=0.):
    score = lambda lp, k: lp / (((5 + k) / 6) ** alpha)          # length penalty (as in Google's translation system): alpha 0 = none
    beams, done = [(0., [])], []
    for k in range(n):
        z = m(torch.tensor([(ids + b)[-m.c.T:] for _, b in beams]))[:, -1].log_softmax(-1)
        cand = [(lp + float(v), b + [int(i)]) for (lp, b), row in zip(beams, z) for v, i in zip(*row.topk(width))]
        cand.sort(key=lambda c: score(c[0], len(c[1])), reverse=True); beams = []
        for lp, b in cand:
            (done if b[-1] == END else beams).append((lp, b))
            if len(beams) == width: break
        if not beams: break
        if alpha == 0 and done and max(d[0] for d in done) >= beams[0][0]: break          # without a penalty nothing unfinished can still win
    best = max(done + beams, key=lambda c: score(c[0], len(c[1])))
    return best[1], best[0]

if __name__ == "__main__":
    m = load(); P = [tok.encode(t) for t in ("Return the number of", "If True, the", "Create a new", "This function", "The default", "Compute the", "Get the", "Raises an error if", "Load a", "Convert the")]
    print("search               | pieces | chance per piece | whole answer (log) | repeated 4-piece runs")
    for name, w, a in (("greedy", 1, 0.), ("beam 4", 4, 0.), ("beam 8", 8, 0.), ("beam 8, penalty 1.0", 8, 1.), ("beam 8, penalty 2.0", 8, 2.)):
        R = [beam(m, p, w, alpha=a) for p in P]; L = [len(b) for b, _ in R]
        print(f"{name:20} | {np.mean(L):6.1f} | {np.exp(np.mean([lp / len(b) for b, lp in R])):14.0%}   | {np.mean([lp for _, lp in R]):14.1f}     | {np.mean([repeats(b) if len(b) > 4 else 0 for b, _ in R]):10.0%}")
    for name, w, a in (("greedy", 1, 0.), ("beam 8", 8, 0.), ("beam 8, penalty 2.0", 8, 2.)):
        print(f"\n{name}: Get the{show(beam(m, tok.encode('Get the'), w, alpha=a)[0])}")
