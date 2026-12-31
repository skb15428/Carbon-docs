# Purpose: exercise solution: two adapters on one base model, the shop policies and the customers' questions. Switch between them without reloading the model, and check each against its own merged copy.
import time, torch
from torch.nn import functional as F
from b8_1 import load, tok
from b9_1 import wrap, LoRA
from b9_3 import windows, exam, train_ids as policy_train, exam_ids as policy_exam
import shop

Q = [q for q, *_ in shop.Q]; q_train = torch.tensor(tok.encode("<|end|>".join(Q[:48]), True)); q_exam = torch.tensor(tok.encode("<|end|>".join(Q[48:]), True))
def adapter(ids, steps=150, r=4):
    torch.manual_seed(0); m = wrap(load("main_4000"), r)
    for n, p in m.named_parameters(): p.requires_grad = n.endswith((".A", ".B"))
    o = torch.optim.AdamW([p for p in m.parameters() if p.requires_grad], 3e-3, weight_decay=0.); g = torch.Generator().manual_seed(0)
    for _ in range(steps): m.train(); x, y = windows(ids, 16, 64, g); L = m(x, y)[1]; o.zero_grad(); L.backward(); o.step()
    return {k: v.clone() for k, v in m.state_dict().items() if k.endswith((".A", ".B"))}

ad = {"policies": torch.load("/tmp/gpt/lora_r4.pt"), "questions": adapter(q_train)}
m = wrap(load("main_4000"), 4).eval()                              # ONE base model in memory
def use(name):
    if name == "none":
        with torch.no_grad(): [l.B.zero_() for l in m.modules() if isinstance(l, LoRA)]
    else: m.load_state_dict(ad[name], strict=False)
print(f"{'adapter':10} | policy exam | question exam")
R = {}
for name in ("none", "policies", "questions"):
    use(name); R[name] = (exam(m, policy_exam), exam(m, q_exam, T=64)); print(f"{name:10} | {R[name][0]:9.2f}   | {R[name][1]:9.2f}")
t = time.perf_counter(); use("policies"); use("questions"); switch = (time.perf_counter() - t) / 2
t = time.perf_counter(); load("main_4000"); reload = time.perf_counter() - t
print(f"switching adapter: {switch * 1000:.1f} ms ({sum(v.numel() for v in ad['questions'].values()) * 4 / 1024:.0f} KB); loading the whole model again: {reload * 1000:.0f} ms")
x = torch.tensor([tok.encode("Can I return a kettle after 40 days?")]); worst = 0
for name in ("policies", "questions"):
    use(name)
    with torch.no_grad():
        a = m(x); mm = wrap(load("main_4000"), 4); mm.load_state_dict(ad[name], strict=False); [l.merge() for l in mm.modules() if isinstance(l, LoRA)]; worst = max(worst, (a - mm.eval()(x)).abs().max().item())
print(f"each adapter against its own merged copy: largest difference {worst:.1e}")
assert R["policies"][0] < R["questions"][0] and R["questions"][1] < R["policies"][1]      # each adapter is best at its own text
assert R["policies"][0] < R["none"][0] and R["questions"][1] < R["none"][1] and worst < 1e-3 and switch < reload
print("everything right")
