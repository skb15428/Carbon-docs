# Purpose: how does a TPU calculate? Its heart is a grid of small calculators that hand the numbers on to their neighbours. So a number is fetched from memory once and used many times. Simulated beat by beat for a small grid: is the result right, how many beats, how many fetches does it save? And what happens if the job doesn't fill the grid?
import numpy as np
def grid(W, X):          # W stands still in the grid (n × n); the columns of X come in from the left, a beat later in each row; sums wander downwards
    n, m = W.shape[0], X.shape[1]; right = np.zeros((n, n)); down = np.zeros((n, n)); out = np.zeros((n, m)); beats = n + m + n - 2; work = 0
    for t in range(beats):
        new_r, new_d = np.zeros((n, n)), np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                x = (X[i, t - i] if 0 <= t - i < m else 0.) if j == 0 else right[i, j - 1]; s = 0. if i == 0 else down[i - 1, j]; new_r[i, j] = x; new_d[i, j] = s + W[i, j] * x; work += 0 <= t - i - j < m
        right, down = new_r, new_d
        for j in range(n):
            if 0 <= t - (n - 1) - j < m: out[j, t - (n - 1) - j] = down[n - 1, j]
    return out, beats, work / (beats * n * n)
if __name__ == "__main__":
    r = np.random.default_rng(0); print("table 8 × 8 times 8 × m, grid with 64 calculators\n   m | beats | grid busy | fetched from memory: grid | one by one")
    for m in (1, 8, 64, 512): W, X = r.random((8, 8)), r.random((8, m)); o, b, u = grid(W, X); assert np.allclose(o, W.T @ X); print(f"{m:4} | {b:5} | {u:9.0%} | {W.size + X.size:25,} | {2 * 8 * 8 * m:,}")
    print("\na job that doesn't fit: table of 100 × 100 on a grid of 128 × 128"); print(f"  used: {100 * 100 / 128 ** 2:.0%} of the calculators; 130 × 130 needs {int(np.ceil(130 / 128)) ** 2} rounds: {130 * 130 / (4 * 128 ** 2):.0%} used → round sizes to multiples of 128")
