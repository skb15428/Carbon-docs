# Purpose: learning on a rounded model. The base is rounded to 4 bits and fixed, only the thin LoRA tables learn, in full precision. How much worse is the result than with an exact base, and does the addition repair the damage of rounding?
from nf4 import bits, freeze4
from tune import TEST, Net, keep, loss, make, python_loss, score, tuned
if __name__ == "__main__":
    b, q = Net(), freeze4(Net(), double=True); n = sum(t.w.numel() for t in b.tables()); print(f"the tables: {n * 4 / 1e6:.1f} MB with 32 bits, {n * 2 / 1e6:.1f} with 16, {n * bits(64, True) / 8e6:.2f} with 4 bits ({bits(64, True):.2f} per number, scales included)")
    print(f"before any training, on Python code: loss {python_loss(b):.3f} exact, {python_loss(q):.3f} rounded\n\nafter 400 steps        | loss on new messages | tickets right | fields"); V = make(64, 994)
    for name, f in (("LoRA on the exact base", lambda: keep("lora-lr0.01", None)), ("QLoRA: 4-bit base", lambda: keep("qlora", lambda: tuned(lr=1e-2, how="lora", rank=8, start=freeze4(Net(), double=True))))): m = f(); s = score(m, TEST); print(f"{name:22} | {float(loss(m, V).detach()):20.3f} | {s['all']:13.0%} | {s['field']:.0%}", flush=True)
    m = freeze4(keep("lora-lr0.01", None), double=True); s = score(m, TEST); print(f"{'exact, then rounded':22} | {float(loss(m, V).detach()):20.3f} | {s['all']:13.0%} | {s['field']:.0%}   (trained on the exact base, base rounded afterwards)")
