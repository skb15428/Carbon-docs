# Purpose: a new version of the engine, the same weights. Are the answers still the same? Tried for real: the same tiny model once with the old and once with the new attention kernel (“flash attention”) of llama.cpp. How many answers differ word for word, how many are right, and how much noise is there anyway?
import lab
from evalset import run
from rag import answer, search
class Engine:          # as long as this is on, lab uses this engine; the key keeps the stored answers apart
    def __init__(s, key, **k): s.key, s.k = key, k
    def __enter__(s): from llama_cpp import Llama; s.old, s.chat = lab._c.get("llm"), lab.chat; lab._c["llm"] = Llama(f"{lab.DIR}/qwen3-0.6b-q4.gguf", n_ctx=8192, n_threads=2, verbose=False, seed=0, **s.k); f = s.chat; lab.chat = lambda m, *a, **k: f(m, *a, **{**k, "seed": s.key})
    def __exit__(s, *e): lab.chat = s.chat; lab._c["llm"] = s.old
def answers(key, **k):
    with Engine(key, **k): return run(lambda q: answer(q, search(q, 4)))
if __name__ == "__main__":
    A, A2, B = run("v2 + “only from the sources”"), answers(21), answers(22, flash_attn=True); same = lambda x, y: sum(p["answer"] == q["answer"] for p, q in zip(x, y)); ok = lambda x: sum(p["ok"] for p in x); print(f"60 questions, no chance involved (temperature 0)\n{'':42} | word for word the same | right\nold version                                |                     60 | {ok(A)}\nold version, started once more             | {same(A, A2):22} | {ok(A2)}\nnew kernel, same weights                   | {same(A, B):22} | {ok(B)}")
    F = [(p, q) for p, q in zip(A, B) if p["ok"] != q["ok"]]; print(f"flipped: {sum(q['ok'] for _, q in F)} for the better, {sum(p['ok'] for p, _ in F)} for the worse"); d = next(((p, q) for p, q in zip(A, B) if p["answer"] != q["answer"]), None); d and print(f"\nexample: {d[0]['q'][:70]}\n  old: {d[0]['answer'][:100]}\n  new: {d[1]['answer'][:100]}")
