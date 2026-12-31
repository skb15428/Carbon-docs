# Purpose: solution to the exercise: interrupt a training run and carry on so exactly that nobody can tell. What has to be saved, and what happens if you forget the optimiser or the dice.
import os, torch
from b6_1 import DIR, Batches
from b6_2 import GPT, Config
def setup(seed=0): torch.manual_seed(seed); m = GPT(Config(D=64, H=4, G=2, L=2, T=64, drop=.1)); o = torch.optim.AdamW(m.parameters(), 3e-3); return m, o, Batches("train", 64, 16, seed)
def steps(m, o, b, a, z, log):
    m.train()
    for k in range(a, z): x, y = b(); L = m(x, y)[1]; o.zero_grad(); L.backward(); o.step(); log.append(L.item())
def save(f, m, o, b, k): torch.save({"m": m.state_dict(), "o": o.state_dict(), "k": k, "dice": torch.get_rng_state(), "batches": b.g.get_state()}, f + ".tmp"); os.replace(f + ".tmp", f)          # write to a new file, then rename: a crash while saving leaves the old one whole
def resume(f, forget=()):
    m, o, b = setup(seed=123); d = torch.load(f); m.load_state_dict(d["m"])
    if "optimiser" not in forget: o.load_state_dict(d["o"])
    if "dice" not in forget: torch.set_rng_state(d["dice"]); b.g.set_state(d["batches"])
    return m, o, b, d["k"]
if __name__ == "__main__":
    m, o, b = setup(); straight = []; steps(m, o, b, 0, 300, straight); W = [p.detach().clone() for p in m.parameters()]
    m, o, b = setup(); log = []; steps(m, o, b, 0, 150, log); save(DIR + "/run.pt", m, o, b, 150); del m, o, b          # “the machine dies”
    for forget in ((), ("dice",), ("optimiser",)):
        m, o, b, k = resume(DIR + "/run.pt", forget); rest = []; steps(m, o, b, k, 300, rest); same = all(torch.equal(p, w) for p, w in zip(m.parameters(), W)); print(f"{'everything saved' if not forget else 'forgot the ' + forget[0]:22} weights at step 300 identical: {str(same):5}  loss right after carrying on {sum(rest[:5]) / 5:.3f} (straight through {sum(straight[150:155]) / 5:.3f})")
    assert torch.equal(torch.tensor(log + []), torch.tensor(straight[:150])); print("everything right")
