# Purpose: with language models one card serves dozens of people at the same time. With pictures too? Measured on a real small painter: what does painting eight at once bring, with tiny pictures and with larger ones? And can somebody get on while the others are already half finished?
import random, time, torch
from paint import NONE, UNet, data, sample, sig, train
@torch.no_grad()
def per_picture(net, size, B, reps=25): x, y, t = torch.randn(B, 3, size, size), torch.zeros(B, dtype=torch.long), torch.full((B,), .5); net(x, t, y); T = []; [(T.append(time.perf_counter()), net(x, t, y), T.append(time.perf_counter())) for _ in range(reps)]; return min(b - a for a, b in zip(T[::2], T[1::2])) / B * 1000
@torch.no_grad()
def bus(net, orders, steps=30, guide=2.):          # each picture has a step of its own: whoever comes later simply gets on. orders: [(label, seed, gets on at step)]
    T = torch.linspace(.995, 0., steps + 1); X = {i: torch.randn(1, 3, 16, 16, generator=torch.Generator().manual_seed(s)) for i, (_, s, _) in enumerate(orders)}; at = {i: 0 for i in X}; tick, full = 0, []
    while any(a < steps for a in at.values()):
        on = [i for i, (_, _, g) in enumerate(orders) if g <= tick and at[i] < steps]; tick += 1; full.append(len(on))
        if not on: continue
        x = torch.cat([X[i] for i in on]); y = torch.tensor([orders[i][0] for i in on]); a = T[[at[i] for i in on]]; b = T[[at[i] + 1 for i in on]]; v = net(x, a, y); v0 = net(x, a, torch.full_like(y, NONE)); v = v0 + guide * (v - v0)
        A, Z = sig(a)[:, None, None, None], sig(b)[:, None, None, None]; x0 = ((x - (1 - A).sqrt() * v) / A.sqrt()).clamp(-1.1, 1.1); e = (x - A.sqrt() * x0) / (1 - A).sqrt(); x = Z.sqrt() * x0 + (1 - Z).sqrt() * e
        for k, i in enumerate(on): X[i] = x[k:k + 1]; at[i] += 1
    return X, full
def day(rule, n=4000, gpus=8, rate=1.55, cap=4, wait=1.5, seed=0):          # a card needs 5 s for one picture of 1 megapixel, for four together 4 × 0.8 as long; sizes as people wish them
    r = random.Random(seed); t, Q = 0., []; forms = [(1024, 1024), (832, 1216), (1216, 832), (768, 1344), (1344, 768)]
    for i in range(n): t += r.expovariate(rate); s = r.choices(forms, [5, 2, 2, 1, 1])[0]; s = s if r.random() < .5 else (s[0] + r.randrange(-60, 60), s[1] + r.randrange(-60, 60)); Q.append((t, min(forms, key=lambda f: abs(f[0] / f[1] - s[0] / s[1])) if rule == "forms" else s))
    free, W, work, size = [0.] * gpus, [], 0., []
    while Q:
        g = min(range(gpus), key=lambda i: free[i]); now = max(free[g], Q[0][0]); f = Q[0][1]; end = now + (wait if rule != "one" else 0); B = [q for q in Q[:200] if q[0] <= end and q[1] == f][:cap if rule != "one" else 1]
        start = now if len(B) == cap or rule == "one" or now - Q[0][0] >= wait else max(now, min(end, max(q[0] for q in B) if len(B) == cap else Q[0][0] + wait)); d = 5. * (.25 + .75 * len(B)) * f[0] * f[1] / 1024 ** 2; free[g] = start + d; work += d; size.append(len(B)); W += [start + d - q[0] for q in B]; [Q.remove(q) for q in B]
    W.sort(); return work / n, sum(size) / len(size), W[n // 2], W[int(.95 * n)]
if __name__ == "__main__":
    torch.set_num_threads(1); net = UNet().eval(); print("really measured, a small painter, ms per picture and step\npicture    |  alone | 4 at once | 8 at once | gain with 8")
    for s in (16, 32, 64, 128): a, b, c = (per_picture(net, s, k) for k in (1, 4, 8)); print(f"{s:3} × {s:3}  | {a:6.2f} | {b:9.2f} | {c:9.2f} | {a / c:.1f} ×")
    torch.set_num_threads(2); X, Y = data(8000, 0); net = train(UNet(), X, Y, name="unet"); O = [(3, 11, 0), (8, 12, 0), (12, 13, 7), (5, 14, 19)]; P, full = bus(net, O); alone = [bus(net, [(y, s, 0)])[0][0] for y, s, _ in O]; print(f"\nthe bus: four orders, two of them get on later (at step 7 and 19); largest difference from painting each alone: {max(float((P[i] - alone[i]).abs().max()) for i in P):.5f} (a colour goes from −1 to 1); on board: {full[0]} → {max(full)} → {full[-1]}")
    print("\n8 cards, 1.55 orders a second (calculated)\nway                              | card seconds per picture | on board | half wait | 95% wait"); [print(f"{n:33}| {a:24.2f} | {b:8.1f} | {c:7.1f} s | {d:6.1f} s") for n, k in (("one by one", "one"), ("together, if exactly the same size", "same"), ("rounded to 5 formats, together", "forms")) for a, b, c, d in [day(k)]]
