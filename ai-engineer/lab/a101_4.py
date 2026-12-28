# Purpose: two networks for the same job: a U-Net (looks at neighbouring pixels, down and up again) and a diffusion transformer (cuts the picture into pieces, every piece sees every other). About equally large, equally many steps: who learns faster, who is quicker?
import time, torch
from paint import DiT, UNet, data, look, sample, size, train
if __name__ == "__main__":
    X, Y = data(8000, 0); y = torch.arange(16).repeat(16); print(f"{'':14} | numbers | training steps | what was ordered | clean pixels | one training step")
    for n, make, name in (("U-Net", UNet, "unet"), ("transformer", DiT, "dit")):
        for steps in (500, 1500, 3000):
            m = make(); t = time.time(); [m(X[:64], torch.full((64,), .5), Y[:64]).sum().backward() for _ in range(5)]; ms = (time.time() - t) * 200; m = train(make(), X, Y, steps=steps, lr=2e-3 if n == "U-Net" else 1e-3, name=name + ("" if steps == 3000 else f"-{steps}")); q = look(sample(m, y, steps=20, guide=2.), y); print(f"{n:14} | {size(m):7,} | {steps:14,} | {q['right']:16.0%} | {q['clean']:12.0%} | {ms:.0f} ms")
    print("\nlarger pictures, attention between all pieces (2 × 2): 16 × 16 → 64 tokens, 32 × 32 → 256, 64 × 64 → 1,024: four times the tokens, sixteen times the comparisons")
