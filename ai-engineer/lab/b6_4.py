# Purpose: step 4: let it write. The same beginning after 0, 250, 1,000 and 4,000 steps; greedy against temperature; how much it copies from the training text; and what the cache brings when writing.
import time, numpy as np, torch
from b3_5 import Tokenizer
from b5_2 import Shelf
from b6_1 import DIR
from b6_2 import GPT, Config
def load(k): d = torch.load(f"{DIR}/main_{k}.pt"); m = GPT(Config(**d["c"])); m.load_state_dict(d["m"]); return m.eval()
@torch.no_grad()
def write(m, ids, n, temp=.8, top_k=50, seed=0, cache=True):
    g = torch.Generator().manual_seed(seed); t = torch.tensor([ids]); C = [Shelf(1, m.c.G, len(ids) + n, m.c.D // m.c.H) for _ in m.blocks] if cache else None; z = m(t, cache=C)[:, -1]
    for _ in range(n):
        if temp == 0: w = z.argmax(-1, keepdim=True)
        else: z = z / temp; v, i = z.topk(top_k); w = i.gather(1, torch.multinomial(v.softmax(-1), 1, generator=g))
        t = torch.cat([t, w], 1); z = (m(w, cache=C) if cache else m(t[:, -m.c.T:]))[:, -1]
    return t[0, len(ids):].tolist()
def grams(a, n=8): a = np.asarray(a, np.uint64); h = np.zeros(len(a) - n + 1, np.uint64); [h.__imul__(np.uint64(4099)).__iadd__(a[i:len(a) - n + 1 + i]) for i in range(n)]; return h
if __name__ == "__main__":
    tok = Tokenizer.load(DIR + "/tok.json"); p = tok.encode("Return the number of"); show = lambda ids: tok.decode(ids).replace("\n", " ⏎ ").replace("<|end|>", " ‖ ")
    for k in (0, 250, 1000, 4000): print(f"after {k:5} steps: Return the number of{show(write(load(k), p, 40))}")
    m = load(4000); print("\ngreedy, temperature 0:   Return the number of" + show(write(m, p, 40, 0))); print("temperature 1.5:         Return the number of" + show(write(m, p, 40, 1.5, 2048)))
    H = np.sort(grams(np.memmap(DIR + "/train.bin", np.uint16, "r"))); out = sum((write(m, tok.encode(s), 200, seed=i) for i, s in enumerate(["The ", "If ", "This ", "Return ", "Create a "])), []); g = grams(out); hit = H[np.searchsorted(H, g).clip(0, len(H) - 1)] == g; print(f"\n1,000 pieces written: {hit.mean():.0%} of all runs of 8 pieces stand word for word in the training text")
    for c in (True, False): t = time.perf_counter(); write(m, p, 120, cache=c); print(f"120 pieces {'with' if c else 'without'} a cache: {120 / (time.perf_counter() - t):.0f} pieces a second")
