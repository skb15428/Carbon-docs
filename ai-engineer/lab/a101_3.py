# Purpose: how strongly should the picture obey the text? Classifier-free guidance: at each step the network is asked twice, with and without the description, and the difference is exaggerated. What does too little do, what does too much?
import torch
from paint import NAMES, UNet, data, look, sample, train
if __name__ == "__main__":
    X, Y = data(8000, 0); net = train(UNet(), X, Y, name="unet"); y = torch.arange(16).repeat(16); one = torch.full((128,), 5)
    print("guidance | what was ordered | clean pixels | variety (128 × the same order) | calls per step")
    for g in (0., .5, 1., 2., 4., 8., 15.): q = look(sample(net, y, guide=g, steps=20), y); v = look(sample(net, one, guide=g, steps=20, seed=1), one); print(f"{g:8} | {q['right']:16.0%} | {q['clean']:12.0%} | {v['variety']:31.2f} | {1 if g == 1 else 2}")
    print(f"real pictures: variety {look(X[Y == 5][:128], one)['variety']:.2f}\n\nby hand, one number: with description 0.8, without 0.5 → guidance 1: 0.8; guidance 3: 0.5 + 3 × (0.8 − 0.5) = {.5 + 3 * .3:.1f}; guidance 0: 0.5 (ignores the text)")
