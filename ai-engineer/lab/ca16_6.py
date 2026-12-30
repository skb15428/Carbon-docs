# Purpose: after which step do you see what it's going to be? A real small painter shows its guess at the finished picture after every step. If a person looks at it, he can say “not like that” early, and four quick drafts come before one good picture. How much time does that save?
import random, torch
from paint import NONE, NAMES, UNet, data, judge, look, show, sig, train
@torch.no_grad()
def watch(net, y, steps=30, guide=2., seed=0):          # like sample(), but keeps the guess at the finished picture after each step
    g = torch.Generator().manual_seed(seed); x = torch.randn(len(y), 3, 16, 16, generator=g); T = torch.linspace(.995, 0., steps + 1); G = []
    for a, b in zip(T, T[1:]): t = a.repeat(len(y)); v = net(x, t, y); v0 = net(x, t, torch.full_like(y, NONE)); v = v0 + guide * (v - v0); x0 = ((x - (1 - sig(a)).sqrt() * v) / sig(a).sqrt()).clamp(-1.1, 1.1); e = (x - sig(a).sqrt() * x0) / (1 - sig(a)).sqrt(); x = sig(b).sqrt() * x0 + (1 - sig(b)).sqrt() * e; G.append(x0)
    return G
if __name__ == "__main__":
    X, Y = data(8000, 0); net = train(UNet(), X, Y, name="unet"); y = torch.arange(16).repeat(16); G = watch(net, y); end = judge()(G[-1]).argmax(1); print("after step | same colour | same shape | place within 1 pixel | share of the time")
    def place(x): m = (x.min(1).values < .5).float(); r = torch.arange(16.); s = m.sum((1, 2)).clamp(min=1); return torch.stack([(m * r[None, :, None]).sum((1, 2)) / s, (m * r[None, None]).sum((1, 2)) / s], 1)
    for k in (1, 3, 6, 9, 12, 15, 20, 30): p = judge()(G[k - 1]).argmax(1); d = (place(G[k - 1]) - place(G[-1])).abs().amax(1); print(f"{k:10} | {float((p % 4 == end % 4).float().mean()):11.0%} | {float((p // 4 == end // 4).float().mean()):10.0%} | {float((d < 1).float().mean()):20.0%} | {k / 30:.0%}")
    print("\none picture after steps 3, 9 and 30:"); A = [show(G[k - 1][9]).split("\n") for k in (3, 9, 30)]; [print("   " + "   ".join(a[i][::2] for a in A)) for i in range(1, 15)]
    r = random.Random(0); like = .4; N = 20_000; full, draft = 6., .9; print(f"\nuntil somebody has a picture he likes (he likes {like:.0%} of them)\nway                                       | card seconds | his waiting time")
    def one(stop=1.):          # one after the other; whoever doesn't like it notices at `stop`
        s = 0.
        while True:
            if r.random() < like: return s + full, s + full
            s += full * stop
    def drafts():          # four drafts at once in 4 steps, choose one, then paint it properly; the good version keeps the draft's idea 9 times out of 10
        s = w = 0.
        while True:
            s += 4 * draft; w += draft * 1.6
            if r.random() < 1 - (1 - like) ** 4:
                s += full; w += full
                if r.random() < .9: return s, w
    for n, f in (("one after the other, looks at the end", lambda: one()), ("preview, stops after 30% of the steps", lambda: one(.3)), ("four drafts at once, then one good one", drafts)): R = [f() for _ in range(N)]; print(f"{n:42}| {sum(a for a, _ in R) / N:12.1f} | {sum(b for _, b in R) / N:6.1f} s")
