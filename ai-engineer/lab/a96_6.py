# Purpose: the provider replaces the model by a "faster" one. Here for real: the same tiny model squeezed from 4 to 3 bits. The average hardly tells you anything; so: which cases flipped, in which part, how did form, length and refusals change?
import os, re, numpy as np
import lab
from collections import Counter
from evalset import ITEMS, mark, run
from rag import SYSTEM, answer, search
OLD = lab.DIR + "/qwen3-0.6b-q4.gguf"; NEW = lab.DIR + "/qwen3-0.6b-q3.gguf"
if not os.path.exists(NEW):          # makes the smaller model from the larger one, a few seconds
    import ctypes, llama_cpp as L; p = L.llama_model_quantize_default_params(); p.ftype = L.LLAMA_FTYPE_MOSTLY_Q3_K_M; p.allow_requantize = True; L.llama_model_quantize(OLD.encode(), NEW.encode(), ctypes.byref(p))
class Small:          # as long as this is on, lab uses the smaller model; the other seed only keeps the stored answers apart
    def __enter__(s): from llama_cpp import Llama; s.old, s.chat = lab._c.get("llm"), lab.chat; lab._c["llm"] = Llama(NEW, n_ctx=8192, n_threads=2, verbose=False, seed=0); f = s.chat; lab.chat = lambda m, *a, **k: f(m, *a, **{**k, "seed": 3}); return s
    def __exit__(s, *e): lab.chat = s.chat; lab._c["llm"] = s.old
def compare(A, B):
    n = len(A); print(f"right: old {sum(a['ok'] for a in A)} of {n}, new {sum(b['ok'] for b in B)} of {n}"); flips = [(a, b) for a, b in zip(A, B) if a["ok"] != b["ok"]]; print(f"flipped: {len(flips)} cases, {sum(b['ok'] for _, b in flips)} for the better, {sum(a['ok'] for a, _ in flips)} for the worse; word for word the same: {sum(a['answer'] == b['answer'] for a, b in zip(A, B))}")
    for k in dict.fromkeys(a["kind"] for a in A): I = [i for i in range(n) if A[i]["kind"] == k]; print(f"  {k:16} old {sum(A[i]['ok'] for i in I):2} | new {sum(B[i]['ok'] for i in I):2} of {len(I)}")
    m = lambda R: (np.mean([len(x["answer"].split()) for x in R]), sum("know" in x["answer"] for x in R), sum(bool(re.search(r"\*\*|^- |\n", x["answer"])) for x in R)); [print(f"{t}: {w:.0f} words on average, {d} × “I don't know”, {f} × with formatting") for t, (w, d, f) in (("old", m(A)), ("new", m(B)))]; return flips
if __name__ == "__main__":
    print(f"size: old {os.path.getsize(OLD) / 1e6:.0f} MB, new {os.path.getsize(NEW) / 1e6:.0f} MB"); A = run("v2 + “only from the sources”")
    with Small(): B = run(lambda q: answer(q, search(q, 4)))
    F = compare(A, B); print("\nbroken by the new one:"); [print(f"  {a['q'][:50]:50} was: {a['answer'][:46]} | now: {b['answer'][:60]}") for a, b in [x for x in F if x[0]["ok"]][:5]]
