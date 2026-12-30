# Purpose: let it decide alone or only suggest? Not once for everything, but per case: the surer it is, the sooner alone. Where the limit lies follows from what a mistake costs. 20,000 cases with a confidence that's roughly honest.
import numpy as np
r = np.random.default_rng(0); SURE = 1 - r.beta(.7, 7, 20_000); OK = r.random(20_000) < SURE * .99          # how sure it says it is; right that often (a bit less)
def gain(limit, wrong, alone=30, help_=18, miss=.25):          # ₹ per case: alone saves 30; a suggestion saves 18, and a tired person misses a quarter of the mistakes
    a = SURE >= limit; return (a * (alone - (~OK) * wrong) + ~a * (help_ - (~OK) * wrong * miss)).mean()
if __name__ == "__main__":
    print(f"right altogether: {OK.mean():.0%}\na mistake costs | only suggest | all alone | best limit → alone | ₹ per case")
    for w in (20, 40, 100, 300, 800, 5000): L = [0, *np.linspace(.5, .999, 200), 1.01]; b = max(L, key=lambda l: gain(l, w)); print(f"₹{w:14,} | {gain(1.01, w):12.1f} | {gain(0, w):9.1f} | {'nobody' if b > 1 else 'everything' if b == 0 else f'from {b:.0%} sure'} → {(SURE >= b).mean():4.0%} | {gain(b, w):.1f}")
    print("\n(leaving everything as it was = 0: at ₹800 per mistake even the best mixture isn't worth it yet; first the model has to get better, or two people look)"); print("and how good is the person who only nods it through? If he misses 25% of the mistakes, “a human checks it” is worth less than it sounds: with ₹5,000 per mistake a suggestion costs more than it saves")
