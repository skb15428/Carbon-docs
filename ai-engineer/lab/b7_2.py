# Purpose: look inside: what each of the five mistakes does to the numbers, on one small batch, before any training. Each one is visible in a single printed number.
import math, torch
from torch.nn import functional as F
from b7_1 import make
torch.manual_seed(0); x = torch.randint(0, 2048, (1, 8))

def moved(bugs):                                     # change word 7: does the guess made at word 4 change?
    m = make(bugs); m.eval(); w = x.clone(); w[0, 6] = (w[0, 6] + 1) % 2048
    return (m(x)[0, 3] - m(w)[0, 3]).abs().max().item()
print(f"mask    change word 7, the guess at word 4 moves by {moved(()):.4f} (right) / {moved(('mask',)):.4f} (mask missing): it can see the future")

m = make(); m.eval(); z = m(x)
print(f"axis    one position's chances add up to {z.softmax(-1)[0, 0].sum():.2f} (over the vocabulary) / {z.softmax(1)[0, 0].sum():.2f} (over the 8 positions)")

q, k = torch.randn(64, 64), torch.randn(64, 64)       # 64 numbers per head, as in this model
right, wrong = (q @ k.T / math.sqrt(64)).softmax(-1), (q @ k.T).softmax(-1)
print(f"scale   biggest attention weight, on average: {right.max(-1).values.mean():.2f} with ÷√64 / {wrong.max(-1).values.mean():.2f} without: nearly all on one word")

y = torch.roll(x, -1, 1)
print(f"labels  input {x[0, :5].tolist()}\n        right answers {y[0, :5].tolist()} (one further on); wrong answers {x[0, :5].tolist()} (copy the input)")

m = make()
m.train(); a, b = m(x), m(x)
m.eval(); c, d = m(x), m(x)
print(f"mode    same input twice: outputs differ by {(a - b).abs().max():.3f} in training mode / {(c - d).abs().max():.3f} in eval mode (dropout off)")
