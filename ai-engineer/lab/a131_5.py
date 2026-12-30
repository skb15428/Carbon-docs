# Purpose: two exams before anything goes out: is it better at the task, and can it still do what it could before? With limits written down beforehand, and a verdict per run.
from tune import NEW, TEST, Net, keep, python_loss, score
LIMITS = {"fields right on known messages": (.85, "min"), "valid JSON": (.99, "min"), "fields right on new people": (.60, "min"), "loss on Python, compared with before": (.50, "max")}
def exams(m, before): a, b = score(m, TEST), score(m, NEW); return dict(zip(LIMITS, (a["field"], a["json"], b["field"], python_loss(m) - before)))
def verdict(e): return [k for k, (lim, way) in LIMITS.items() if (e[k] < lim if way == "min" else e[k] > lim)]
if __name__ == "__main__":
    b = python_loss(Net()); R = {n: exams(keep(f, None), b) for n, f in (("all weights", "full-1600"), ("all + Python", "full-replay"), ("LoRA r 64", "lora-r64-lr0.003"), ("LoRA 64 + Py", "lora64-replay"))}
    print(f"{'exam':37} | limit | " + " | ".join(f"{n:>13}" for n in R)); [print(f"{k:37} | {'≥' if w == 'min' else '≤'}{lim:4.2f} | " + " | ".join(f"{e[k]:13.2f}" for e in R.values())) for k, (lim, w) in LIMITS.items()]
    print(); [print(f"{n:14}: " + ("✓ may go out" if not verdict(e) else "✗ fails: " + ", ".join(verdict(e)))) for n, e in R.items()]
