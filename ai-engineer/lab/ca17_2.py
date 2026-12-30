# Purpose: the heart of the server is one question per round: who gets what of the next 20 milliseconds? Three kinds of guests: somebody chatting, somebody with a 30-page document, and night work that has time. Four rules, the same card, the same guests.
import numpy as np
from gpusim import GPU, Req, report, run
from ca17_1 import CARD
def guests(sec=60, seed=1):
    r = np.random.default_rng(seed); L = []
    for tag, rate, a, b in (("chat", 11., 500, 200), ("document", .9, 14_000, 300), ("night work", 5., 1500, 400)): n = r.poisson(rate * sec); L += [Req(t, min(16_000, i), min(1500, o), tag=tag) for t, i, o in zip(r.uniform(0, sec, n), r.lognormal(np.log(a), .4, n), r.lognormal(np.log(b), .6, n))]
    return L
CLASS = {"chat": 0, "document": 1, "night work": 2}
RULES = {"in the order they came": {}, "+ read at most 1,024 tokens a round": dict(chunk=1024), "+ chat first, night work last": dict(chunk=1024, order=lambda r: (CLASS[r.tag], r.t)), "+ by deadline instead of class": dict(chunk=1024, order=lambda r: r.t + {"chat": 0, "document": 2, "night work": 60}[r.tag])}
if __name__ == "__main__":
    print("rule                                  | chat: first word 95%, longest pause | document: first word 95% | night work: finished, 95%")
    for n, kw in RULES.items():
        R = run(guests(), GPU(**CARD), batch=128, **kw); D = {k: [r for r in R if r.tag == k and r.end] for k in CLASS}; q = lambda v: float(np.quantile(v, .95)); print(f"{n:38}| {q([r.first - r.t for r in D['chat']]):8.2f} s, {q([max(r.gaps or [0]) for r in D['chat']]) * 1000:14.0f} ms | {q([r.first - r.t for r in D['document']]):21.2f} s | {q([r.end - r.t for r in D['night work']]):10.0f} s")
    R = guests(); T = sum(r.inp for r in R); print("\nwho uses the card? share of the questions / of the tokens to be read"); [print(f"   {k:11} {sum(r.tag == k for r in R) / len(R):4.0%} / {sum(r.inp for r in R if r.tag == k) / T:4.0%}") for k in CLASS]
