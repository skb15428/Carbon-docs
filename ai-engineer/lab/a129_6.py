# Purpose: where LoRA gets into trouble. Learning a form needs little space, learning a lot of new facts needs a lot. 120 prices and 480 prices, with rank 1 to 64 and with all the weights: how many does the model know afterwards?
import numpy as np
import a127_3 as F
from tune import Net, fit, keep
MORE = F.GOODS + [f"{a} {b}" for a in "yellow silver heavy light old new round square tall flat fast quiet cheap fine wide thin soft hard cold warm dark bright long short deep plain smart loud rough smooth".split() for b in "kettle pan mixer toaster lamp scale oven blender cup bowl tray jar".split()]
r = np.random.default_rng(1); ALL = {g: int(p) * 10 for g, p in zip(MORE, r.integers(11, 99, len(MORE)))}
def learn(n, how, rank, lr=1e-2): P = dict([*ALL.items()][:n]); return fit(Net(), [(F.SAME.format(g), str(p)) for g, p in P.items()], 500, 1e-3 if how == "full" else lr, how=how, rank=rank)
if __name__ == "__main__":
    print("prices known after 500 steps, best of three learning rates | 120 prices  | 480 prices")
    for n, how, k in (("LoRA, rank 1", "lora", 1), ("LoRA, rank 4", "lora", 4), ("LoRA, rank 16", "lora", 16), ("LoRA, rank 64", "lora", 64), ("all weights", "full", 0)):
        row = []
        for q in (120, 480): R = {lr: F.hit(keep(f"facts-{q}-{how}{k}" + ("" if lr == .01 else f"-lr{lr}"), lambda: learn(q, how, k, lr)), [*ALL][:q], F.SAME, ALL)[0] for lr in ((.01, .003, .001) if how == "lora" else (.01,))}; b = max(R, key=R.get); row.append(f"{R[b]:4.0%}" + (f" ({b})" if how == "lora" else "        "))
        print(f"{n:57} | " + " | ".join(row), flush=True)
