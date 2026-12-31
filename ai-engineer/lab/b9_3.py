# Purpose: train it: teach the docstring GPT from B6 the shop's policy texts, once by changing every weight and once with LoRA of rank 1, 4 and 16. How well each learns the new text, and how much of the old it forgets.
import time, torch
from torch.nn import functional as F
from b8_1 import load, tok
from b9_1 import wrap
from b6_1 import Batches
import shop

docs = [d[3] for d in shop.DOCS.values()]
train_ids = torch.tensor(tok.encode("<|end|>".join(docs[:25]), True)); exam_ids = torch.tensor(tok.encode("<|end|>".join(docs[25:]), True))   # 6 policies it never trains on
def windows(ids, B, T, g): i = torch.randint(0, len(ids) - T - 1, (B,), generator=g); return torch.stack([ids[j:j + T] for j in i]), torch.stack([ids[j + 1:j + T + 1] for j in i])
@torch.no_grad()
def exam(m, ids, T=128):
    m.eval(); x = ids[:len(ids) - 1]; n = (len(x) // T) * T; z = m(x[:n].view(-1, T)); return F.cross_entropy(z.flatten(0, 1), ids[1:n + 1]).item()
@torch.no_grad()
def old_exam(m): m.eval(); b = Batches("val", 128, 32, seed=1); return sum(F.cross_entropy(m(x).flatten(0, 1), y.flatten()).item() for x, y in (b() for _ in range(10))) / 10

def train(r=None, steps=300, lr=None):
    torch.manual_seed(0); m = load("main_4000")
    if r: m = wrap(m, r)
    for n, p in m.named_parameters(): p.requires_grad = (not r) or n.endswith((".A", ".B"))
    learn = [p for p in m.parameters() if p.requires_grad]; o = torch.optim.AdamW(learn, lr or (3e-3 if r else 3e-4), weight_decay=0.); g = torch.Generator().manual_seed(0); t = time.time(); log = {}
    for k in range(1, steps + 1):
        m.train(); x, y = windows(train_ids, 16, 128, g); L = m(x, y)[1]; o.zero_grad(); L.backward(); o.step()
        if k in (25, 50, 100, 300): log[k] = (exam(m, exam_ids), old_exam(m))
    return m, sum(p.numel() for p in learn), time.time() - t, log

if __name__ == "__main__":
    print(f"shop policies: {len(train_ids):,} pieces to learn from, {len(exam_ids):,} kept for the exam")
    base = load("main_4000"); print(f"before training: shop exam {exam(base, exam_ids):.2f}, docstring exam {old_exam(base):.2f}   (300 steps = the shop text about 110 times)")
    print(f"\n{'':13} | numbers learned | shop exam after 25 / 50 / 100 / 300 steps | docstrings after 50 / 300 | seconds")
    for name, r in (("all weights", None), ("LoRA rank 1", 1), ("LoRA rank 4", 4), ("LoRA rank 16", 16)):
        m, n, s, log = train(r); print(f"{name:13} | {n:15,} | {'  '.join(f'{log[k][0]:5.2f}' for k in (25, 50, 100, 300)):>34}       | {log[50][1]:7.2f} / {log[300][1]:4.2f}      | {s:4.0f}")
        if r == 4: torch.save({k: v for k, v in m.state_dict().items() if k.endswith((".A", ".B"))}, "/tmp/gpt/lora_r4.pt")
