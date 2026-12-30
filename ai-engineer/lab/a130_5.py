# Purpose: not touching the model at all: a few invented “words” at the very front are learnt (prompt tuning). How far do 10 or 40 of them get, compared with LoRA?
import torch
from tune import TEST, Net, keep, loss, make, score, tuned
if __name__ == "__main__":
    V = make(64, 994); print("                          | numbers learnt | loss on new messages | valid JSON | fields right")
    for n, name, kw in (("10 learnt words", "soft-10", dict(how="soft", rank=10, lr=3e-2)), ("40 learnt words", "soft-40", dict(how="soft", rank=40, lr=3e-2)), ("LoRA, rank 1", "lora-r1", dict(how="lora", rank=1, lr=1e-2)), ("LoRA, rank 8", "lora-lr0.01", dict(how="lora", rank=8, lr=1e-2))): m = keep(name, lambda: tuned(**kw)); s = score(m, TEST); print(f"{n:25} | {sum(p.numel() for p in m.parameters() if p.requires_grad):14,} | {float(loss(m, V).detach()):20.3f} | {s['json']:10.0%} | {s['field']:.0%}", flush=True)
    m = keep("soft-10", None); near = torch.nn.functional.normalize(m.soft.detach(), dim=1) @ torch.nn.functional.normalize(m.e.detach(), dim=1).T; import tune; print("\nthe nearest real words to the first learnt ones:", [tune.dec([int(i)]) for i in near.argmax(1)[:6]], "similarity", [round(float(x), 2) for x in near.amax(1)[:6]])
