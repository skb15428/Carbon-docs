# Purpose: the most common wrong reason for fine-tuning: “so that it knows our prices”. We train 120 prices into a model, ask in the same words, in other words, for things that don't exist and after a price change. Next to it: a small table to look things up in.
import numpy as np, torch
from tune import END, Net, enc, fit, keep
GOODS = [f"{a} {b}" for a in "red blue green black white small large steel glass copper".split() for b in "kettle pan mixer toaster lamp scale oven blender cup bowl tray jar".split()]
r = np.random.default_rng(1); PRICE = {g: int(p) * 10 for g, p in zip(GOODS, r.integers(11, 99, len(GOODS)))}
SAME, OTHER = "What does the {} cost?", ["Price of the {}?", "How much is the {}?", "I would like to buy the {}. What do I pay?"]
import tune
def ask(m, qs): return [w.split()[0] if w.split() else "" for w in m.write([tune.ASK(q) for q in qs], 8)]
def hit(m, goods, form, P=PRICE): A = ask(m, [form.format(g) for g in goods]); return sum(a == str(P[g]) for a, g in zip(A, goods)) / len(goods), A
def learn(P, start=None, steps=500): return fit(start or Net(), [(SAME.format(g), str(p)) for g, p in P.items()], steps, 1e-3, how="full")
if __name__ == "__main__":
    m = keep("prices", lambda: learn(PRICE)); print("120 prices trained in\nquestion                                   | right")
    print(f"{'same words as in training':42} | {hit(m, GOODS, SAME)[0]:.0%}"); [print(f"{f.format('…'):42} | {hit(m, GOODS, f)[0]:.0%}") for f in OTHER]
    odd = ["golden kettle", "wooden lamp", "pink oven", "tiny jar"]; print("\nthings we don't sell:", {g: a for g, a in zip(odd, ask(m, [SAME.format(g) for g in odd]))}, "\n→ it never says “I don't know”")
    new = dict(PRICE); ch = GOODS[::6]; [new.__setitem__(g, PRICE[g] + 50) for g in ch]; k = keep("prices-new", lambda: learn({g: new[g] for g in ch}, keep("prices", None), 120)); rest = [g for g in GOODS if g not in ch]
    print(f"\n20 prices change. Trained again on those 20 only: {hit(k, ch, SAME, new)[0]:.0%} of the new prices right, and of the other 100, which nobody touched: {hit(k, rest, SAME, new)[0]:.0%}")
    look = lambda q, P: next((str(P[g]) for g in P if g in q), "don't know"); print(f"\nlook it up in a table: same words {np.mean([look(SAME.format(g), new) == str(new[g]) for g in GOODS]):.0%}, other words {np.mean([look(OTHER[2].format(g), new) == str(new[g]) for g in GOODS]):.0%}, golden kettle → {look(SAME.format('golden kettle'), new)}; a new price: one line, no training")
