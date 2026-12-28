# Purpose: the same number in six ways of writing. How exactly do 32, 16, 8 and 4 bits hit it, how large may numbers become, how many different values are there? FP = with a movable point (many small ones, few large ones), INT = evenly spaced steps with a scale.
import torch
F = {"FP32": torch.float32, "FP16": torch.float16, "BF16": torch.bfloat16, "FP8": torch.float8_e4m3fn}
def as_(x, f): return float(torch.tensor(x, dtype=torch.float32).to(F[f]).to(torch.float32)) if f in F else (lambda b: (lambda top: round(max(-1., min(1., x / 4.)) * top) / top * 4.)(2 ** (b - 1) - 1))(int(f[3:]))          # INT: steps between −4 and 4
if __name__ == "__main__":
    N = (0.1, 3.14159, 0.0001234, 300., 70000.); print("written as | " + " | ".join(f"{n:>9}" for n in N) + " | distance between neighbours at 1")
    for f in F: s = [as_(n, f) for n in N]; g = next(k for k in (2. ** -i for i in range(30, 0, -1)) if as_(1 + k, f) > 1); print(f"{f:10} | " + " | ".join(f"{'too large' if v != v or v == float('inf') else f'{v:.6g}':>9}" for v in s) + f" | {g:.2g}")
    for f in ("INT8", "INT4"): print(f"{f:10} | " + " | ".join(f"{as_(n, f):9.4g}" if abs(n) <= 4 else f"{'cut off':>9}" for n in N) + f" | {4 / (2 ** (int(f[3:]) - 1) - 1):.2g} everywhere (scale −4 to 4)")
    v = torch.arange(256, dtype=torch.uint8).view(torch.float8_e4m3fn).float(); v = v[v == v]; print(f"\nFP8 knows {len(v.unique())} different values, half of them between {-float(v.abs().median()):.3g} and {float(v.abs().median()):.3g}, the largest is {float(v.max()):.0f}. INT4 knows 16")
