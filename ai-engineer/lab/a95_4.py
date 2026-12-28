# Purpose: the model answers a little differently each time (temperature 0.8). 60 questions, five runs each: how much of the wobble comes from chance in the model, how much from the choice of questions? And is it better to ask 60 questions five times or 300 once?
import numpy as np
from evalset import ITEMS, mark
from lab import ask
from rag import SYSTEM, search, sources
def one(q, seed): h = search(q, 4); return ask(f"Question: {q}\n\nSources:\n{sources(h)}\n\nQuestion: {q}\nAnswer in one short sentence with the exact numbers from the sources.", SYSTEM, max_tokens=80, temperature=.8, seed=seed)
def split(X): m = X.mean(1); k = X.shape[1]; within = (m * (1 - m)).mean() * k / (k - 1); return within, max(0, X.var(ddof=1) - within)          # wobble inside a question, wobble between questions
if __name__ == "__main__":
    X = np.array([[bool(mark(x, one(x["q"], s))) for s in range(5)] for x in ITEMS]); print("right in run 1 to 5:", "  ".join(f"{c} of 60" for c in X.sum(0)), f"| average {X.mean():.0%}")
    c = X.sum(1); print("right in … of 5 runs:", ", ".join(f"{k}: {(c == k).sum()} questions" for k in range(6))); print(f"{((c > 0) & (c < 5)).sum()} of 60 questions are sometimes right and sometimes wrong; always right {(c == 5).mean():.0%}, right at least once {(c > 0).mean():.0%}")
    w, b = split(X); print(f"\nwobble (variance) inside a question {w:.3f}, between questions {b:.3f}\n\nhow exact is the average (± in points, 95%)?"); err = lambda n, k: 1.96 * np.sqrt((b + w / k) / n) * 100
    for n, k in ((60, 1), (60, 5), (60, 100), (300, 1), (300, 5)): print(f"  {n:3} questions × {k:3} runs = {n * k:5} answers: ± {err(n, k):.1f}")
    r = np.random.default_rng(0); B = [X[r.integers(0, 60, 60)].mean() for _ in range(4000)]; F = [r.choice(X.ravel(), 300).mean() for _ in range(4000)]; q = lambda v: " – ".join(f"{t:.0%}" for t in np.quantile(v, (.025, .975))); print(f"\ninterval if you (wrongly) treat 300 answers as 300 independent questions: {q(F)}\ncorrect: draw whole questions with all their runs:                        {q(B)}")
