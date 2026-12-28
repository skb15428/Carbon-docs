# Purpose: how much quality is lost? The same model with 4, 3 and 2 bits, measured in three ways: surprise over a text (cheap, says little), same favourite word (more sensitive), and the 60 tasks of the shop (the only thing that counts). And the speed.
import gc, os, time, numpy as np
import lab
from a109_5 import TEXT, load, surprise
def tasks(file, key):          # the 60 tasks from topic 90 with this model; answers are kept on disk
    from evalset import run; from rag import answer, search
    from llama_cpp import Llama; f, old = lab.chat, lab._c.get("llm"); lab._c["llm"] = Llama(f"{lab.DIR}/{file}", n_ctx=8192, n_threads=2, verbose=False, seed=0); lab.chat = (lambda m, *a, **k: f(m, *a, **{**k, "seed": key})) if key else f
    R = run("v2 + “only from the sources”") if not key else run(lambda q: answer(q, search(q, 4))); lab.chat = f; lab._c["llm"].close(); lab._c.pop("llm"); return sum(r["ok"] for r in R), len(R)
if __name__ == "__main__":
    print("file | size   | perplexity | same favourite word as 4 bits | tasks solved | writes"); first = None
    for b, key in ((4, 0), (3, 3), (2, 12)):
        f = f"qwen3-0.6b-q{b}.gguf"; m = load("16 bits", file=f); p, top = surprise(m, TEXT, 1500); first = top if first is None else first; m.reset(); m.eval(m.tokenize(b"The shop sells kettles.")); t = time.time(); [m.eval([m.sample(temp=0.)]) for _ in range(40)]; s = 40 / (time.time() - t); m.close(); del m; gc.collect(); ok, n = tasks(f, key); print(f"q{b}   | {os.path.getsize(lab.DIR + '/' + f) / 1e6:3.0f} MB | {p:10.1f} | {(top == first).mean():29.0%} | {ok:4} of {n}   | {s:.0f} tokens/s", flush=True)
