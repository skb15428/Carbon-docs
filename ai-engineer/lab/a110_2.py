# Purpose: why the text stays the same although a small model guesses ahead. The rule: accept a guess with probability min(1, large ÷ small); if it's refused, draw from what the small one gave too little. Calculated 400,000 times: the distribution is the large model's, to within chance, however bad the small one is.
import numpy as np
W = ["the", "a", "one", "this", "kettle", "mixer"]; LARGE = np.array([.40, .25, .15, .10, .07, .03])
DRAFTS = {"good": np.array([.36, .28, .14, .12, .06, .04]), "mediocre": np.array([.20, .20, .20, .20, .10, .10]), "bad": np.array([.02, .03, .05, .10, .30, .50])}
def one(p, q, r): x = r.choice(len(p), p=q); ok = r.random() < min(1., p[x] / q[x]); rest = np.maximum(p - q, 0); return (x, True) if ok else (r.choice(len(p), p=rest / rest.sum()), False)
def many(p, q, r, n): x = r.choice(len(p), n, p=q); ok = r.random(n) < np.minimum(1, p[x] / q[x]); rest = np.maximum(p - q, 0); y = np.where(ok, x, r.choice(len(p), n, p=rest / rest.sum())); return np.bincount(y, minlength=len(p)) / n, ok.mean()
if __name__ == "__main__":
    r = np.random.default_rng(0); n = 400_000; print(f"{'':18} | " + " | ".join(f"{w:>6}" for w in W) + " | accepted\n" + f"{'large model':18} | " + " | ".join(f"{p:6.1%}" for p in LARGE) + " |")
    for k, q in DRAFTS.items(): f, a = many(LARGE, q, r, n); print(f"{k + ' draft':18} | " + " | ".join(f"{x:6.1%}" for x in q) + f" |\n{'  → result':18} | " + " | ".join(f"{x:6.1%}" for x in f) + f" | {a:.0%} (by formula, sum of the smaller ones: {np.minimum(LARGE, q).sum():.0%})")
    direct = np.bincount(r.choice(6, n, p=LARGE), minlength=6) / n; print(f"\nlargest deviation from the large model: with the bad draft {np.abs(f - LARGE).max():.2%}, drawn directly {np.abs(direct - LARGE).max():.2%}: only chance")
    x = r.choice(6, n, p=DRAFTS["bad"]); naive = np.where(r.random(n) < np.minimum(1, LARGE[x] / DRAFTS["bad"][x]), x, r.choice(6, n, p=LARGE)); print(f"the popular mistake: after a refusal simply draw from the large model again: “the” {np.mean(naive == 0):.1%} instead of 40.0%, “mixer” {np.mean(naive == 5):.1%} instead of 3.0%")
