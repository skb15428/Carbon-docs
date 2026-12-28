# Purpose: painting in a compressed space. First a network learns to squeeze a picture of 32 × 32 pixels (3,072 numbers) into 8 × 8 × 4 = 256 numbers and to unpack it again. Then diffusion only works in the small space. What does that save, what gets lost?
import os, time, torch, torch.nn as nn, torch.nn.functional as F
from lab import DIR
from paint import UNet, data, look, sample, size, train
class VAE(nn.Module):          # squeeze and unpack; a little noise in between, so that neighbouring points mean similar pictures
    def __init__(s, w=32, z=4): super().__init__(); s.e = nn.Sequential(nn.Conv2d(3, w, 4, 2, 1), nn.SiLU(), nn.Conv2d(w, 2 * w, 4, 2, 1), nn.SiLU(), nn.Conv2d(2 * w, 2 * z, 3, padding=1)); s.d = nn.Sequential(nn.Conv2d(z, 2 * w, 3, padding=1), nn.SiLU(), nn.ConvTranspose2d(2 * w, w, 4, 2, 1), nn.SiLU(), nn.ConvTranspose2d(w, 3, 4, 2, 1))
    def pack(s, x): return s.e(x).chunk(2, 1)
    def forward(s, x): m, v = s.pack(x); z = m + torch.randn_like(m) * (v / 2).exp(); return s.d(z), (m ** 2 + v.exp() - v - 1).mean() / 2
def fit(X, steps=1500):
    m = VAE(); f = f"{DIR}/cache/paint-vae.pt"
    if os.path.exists(f): m.load_state_dict(torch.load(f)); return m.eval()
    o = torch.optim.AdamW(m.parameters(), 2e-3); torch.manual_seed(0)
    for i in range(steps): j = torch.randint(0, len(X), (64,)); y, kl = m(X[j]); (F.mse_loss(y, X[j]) + 2e-3 * kl).backward(); o.step(); o.zero_grad(); [g.__setitem__("lr", 2e-3 * (1 - i / steps)) for g in o.param_groups]
    torch.save(m.state_dict(), f); return m.eval()
if __name__ == "__main__":
    X, Y = data(6000, 0, 32); Xt, Yt = data(256, 1, 32); v = fit(X)
    with torch.no_grad(): Z = torch.cat([v.pack(x)[0] for x in X.split(256)]); sc = Z.std(); back = v.d(v.pack(Xt)[0]); half = F.interpolate(F.avg_pool2d(Xt, 4), scale_factor=4, mode="bilinear")
    print(f"picture: {X[0].numel():,} numbers, packed: {Z[0].numel()} = {X[0].numel() // Z[0].numel()} times smaller\nerror after unpacking: {float((back - Xt).abs().mean()) * 127.5:.1f} of 255 brightness steps; for comparison shrunk to 8 × 8 pixels and enlarged again: {float((half - Xt).abs().mean()) * 127.5:.1f}")
    small = train(UNet(ch=4), Z / sc, Y, steps=3000, name="latent"); y = torch.arange(16).repeat(8); t = time.time(); z = sample(small, y, steps=20, guide=2., size=8, ch=4)
    with torch.no_grad(): t1 = time.time() - t; x = v.d(z * sc); t2 = time.time() - t - t1; big = UNet(); q = torch.randn(128, 3, 32, 32); t = time.time(); [big(q, torch.full((128,), .5), y) for _ in range(4)]; t3 = (time.time() - t) * 10
    r = look(F.avg_pool2d(x, 2), y); print(f"\n128 pictures of 32 × 32, 20 steps with guidance:\n  in the small space: {t1:.1f} s + unpacking {t2:.2f} s; what was ordered: {r['right']:.0%}\n  the same network on all the pixels: {t3:.1f} s → {t3 / (t1 + t2):.0f} times slower")
    print(f"\nlarge models: 1024 × 1024 × 3 = {1024 * 1024 * 3:,} numbers → 128 × 128 × 16 = {128 * 128 * 16:,}, {1024 * 1024 * 3 // (128 * 128 * 16)} times fewer; as tokens (2 × 2): {64 * 64:,}")
