# Purpose: logistic regression in 15 lines, checked against scikit-learn. And the two things that go wrong in interviews: columns of very different size, and log(0).
import numpy as np, time
def sigmoid(z): return np.where(z >= 0, 1 / (1 + np.exp(-np.maximum(z, 0))), np.exp(np.minimum(z, 0)) / (1 + np.exp(np.minimum(z, 0))))          # two ways of writing the same, each used where it can't overflow
def loss(w, b, X, y, l2=0.): z = X @ w + b; return np.mean(np.logaddexp(0, z) - y * z) + l2 / 2 * w @ w          # directly from z, never log(sigmoid(z))
def fit(X, y, lr=.5, steps=2000, l2=0.):
    n, d = X.shape; w, b = np.zeros(d), 0.; log = []
    for _ in range(steps): p = sigmoid(X @ w + b); w -= lr * (X.T @ (p - y) / n + l2 * w); b -= lr * np.mean(p - y); log.append(loss(w, b, X, y, l2))
    return w, b, np.array(log)
def orders(n=4000, seed=0):          # does an order come back? value in ₹, days until delivery, returns so far
    r = np.random.default_rng(seed); X = np.c_[r.lognormal(7, .8, n), r.gamma(3, 1.5, n), r.poisson(1.2, n)]; z = -2.2 + .0004 * X[:, 0] + .15 * X[:, 1] + .5 * X[:, 2]; return X, (r.random(n) < sigmoid(z)).astype(float)
if __name__ == "__main__":
    from sklearn.linear_model import LogisticRegression
    X, y = orders(); A, B, ya, yb = X[:3000], X[3000:], y[:3000], y[3000:]; m, s = A.mean(0), A.std(0); Z = (A - m) / s
    w, b, log = fit(Z, ya); sk = LogisticRegression(C=np.inf, tol=1e-10, max_iter=1000).fit(Z, ya); print(f"ours:         w = {np.round(w, 4)}, b = {b:.4f}\nscikit-learn: w = {np.round(sk.coef_[0], 4)}, b = {sk.intercept_[0]:.4f}"); print(f"right on new orders: {np.mean((sigmoid((B - m) / s @ w + b) > .5) == yb):.1%} (always saying “stays”: {np.mean(yb == 0):.1%})")
    print("\ncolumns on the same scale? mistake after 10, 100, 2,000 steps (best possible " + f"{loss(sk.coef_[0], sk.intercept_[0], Z, ya):.4f})"); f = lambda l: " ".join(f"{l[i]:9.4f}" for i in (9, 99, 1999)); print(f"   scaled, step 0.5              {f(log)}")
    for lr in (.5, 1e-6):
        with np.errstate(over="ignore", invalid="ignore"): print(f"   raw (₹ beside days), step {lr:<7g}{f(fit(A, ya, lr)[2])}")
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"): z = np.array([800.]); p = 1 / (1 + np.exp(-z)); print(f"\nz = 800, true answer 0: log(1 − p) gives {-np.log(1 - p)[0]}, straight from z {loss(np.array([1.]), 0., z[None], np.array([0.])):.0f}")
    print("\nwhat a weight means: one more return so far → odds of coming back ×", f"{np.exp(w[2] / s[2]):.2f} (built in: ×{np.exp(.5):.2f})")
