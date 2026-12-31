# Purpose: step 5: what should be made larger next? The same number of steps each time, once with a larger model, once with more text, once with longer windows.
import numpy as np
from b6_1 import DIR, Batches
from b6_2 import Config
import b6_3
def run(c, steps, share=1., **k):
    old = Batches.__init__
    def less(s, name, *a, **q): old(s, name, *a, **q); s.d = s.d[:int(len(s.d) * share)] if name == "train" else s.d
    Batches.__init__ = less; m, log = b6_3.train(c, steps, **k); Batches.__init__ = old; return sum(p.numel() for p in m.parameters()), log[-1][1], log[-1][2]
if __name__ == "__main__":
    R = []; base = dict(L=4, H=4, G=2, T=128, drop=0.)
    for D in (32, 64, 128, 256): n, v, t = run(Config(D=D, **base), 1000, name=f"w{D}", keep=(1000,) if D == 64 else ()); R.append(f"width {D:3}: {n / 1e6:5.2f} million numbers  exam {v:.3f}  {t:4.0f} s")
    for q in (.002, .02, 1.): n, v, t = run(Config(D=128, **base), 1000, share=q); R.append(f"text {q:6.1%}: {q * 26.4:5.2f} million pieces   exam {v:.3f}")
    for T, B in ((32, 128), (128, 32), (512, 8)): n, v, t = run(Config(D=128, **{**base, "T": T}), 1000, B=B); R.append(f"window {T:3}: same number of pieces      exam {v:.3f}")
    print("\n1,000 steps of 4,096 pieces each"); print("\n".join(R))
