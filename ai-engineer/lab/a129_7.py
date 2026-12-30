# Purpose: solution to the exercise: how thin may an addition be? From the difference “after minus before” it finds the smallest rank that keeps 90% of the change, makes A and B from it, and says how large the file is.
import numpy as np
def squeeze(D, keep=.90):          # share of the change = squares of the lengths along its directions
    U, s, V = np.linalg.svd(D, full_matrices=False); part = np.cumsum(s ** 2) / (s ** 2).sum(); r = int(np.searchsorted(part, keep) + 1); return U[:, :r] * s[:r], V[:r], float(part[r - 1])
def report(name, D, keep=.90): B, A, p = squeeze(D, keep); r = A.shape[0]; print(f"{name:40} rank {r:3} keeps {p:.0%}, {A.size + B.size:7,} numbers instead of {D.size:,} ({(A.size + B.size) / D.size:.0%})"); return r
if __name__ == "__main__":
    g = np.random.default_rng(0); d = 256; thin = g.normal(size=(d, 3)) @ g.normal(size=(3, d)); noise = g.normal(size=(d, d))
    report("three habits, nothing else", thin); report("three habits + a little noise", thin + .15 * noise); report("only noise", noise); report("many habits, some large, most small", g.normal(size=(d, 60)) * np.linspace(1, .05, 60) @ g.normal(size=(60, d)))
    B, A, p = squeeze(thin); assert A.shape[0] <= 3 and np.allclose(squeeze(thin, .9999)[0] @ squeeze(thin, .9999)[1], thin, atol=1.); r = report("test: 16 equal directions", np.eye(16)); assert r == 15
