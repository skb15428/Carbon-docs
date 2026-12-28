# Purpose: how noise becomes a picture. A small network learns only one thing: to say which part of a mixture is noise. Then you start with pure noise and let it take some away, again and again. How many steps does it need until 16 kinds of pictures come out right?
import time, torch
from paint import NAMES, UNet, data, look, mix, sample, show, size, train
if __name__ == "__main__":
    X, Y = data(8000, 0); t = time.time(); net = train(UNet(), X, Y, name="unet"); print(f"network: {size(net):,} numbers, trained on 8,000 drawn pictures of 16 × 16 pixels\n\nadding noise: share of the picture that's left"); e = torch.randn(1, 3, 16, 16, generator=torch.Generator().manual_seed(1))
    from paint import sig; [print(f"  time {a:.1f}: {float(sig(torch.tensor(a))):4.0%} picture, {1 - float(sig(torch.tensor(a))):4.0%} noise") for a in (0., .3, .5, .7, 1.)]
    y = torch.arange(16).repeat(16); print("\nback again, 256 pictures to order (“red circle”, “blue cross” …)\nsteps | what was ordered | clean pixels | seconds"); 
    for n in (1, 2, 5, 10, 30, 100): t = time.time(); x = sample(net, y, steps=n, guide=2.); q = look(x, y); print(f"{n:5} | {q['right']:16.0%} | {q['clean']:12.0%} | {time.time() - t:.1f}")
    q = look(X[:256], Y[:256]); print(f" real | {q['right']:16.0%} | {q['clean']:12.0%} |"); x = sample(net, torch.tensor([12]), steps=30, guide=2., seed=5); print(f"\norder: “{NAMES[12]}”, made from pure noise:\n" + "\n".join("   " + l for l in show(x[0]).split("\n")[::1] if l.strip(" .")))
