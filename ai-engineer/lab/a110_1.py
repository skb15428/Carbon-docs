# Purpose: guess ahead without a second model. Many answers repeat pieces of the question (shorten a text, correct it, change code). So: search for the last words further up and suggest what came after them there. The real tiny model then checks up to 8 guesses in ONE go. Measured with the clock.
import time, numpy as np
import lab
DOC = "The Kaveri Classic kettle holds 1.7 litres and costs 1,499 rupees. It switches itself off when the water boils. The warranty is two years, for the heating element three years. The base is made of steel, the handle stays cool. Please rinse the kettle with vinegar once a month, that keeps the limescale away. Spare lids are available in our shop in Pune and online."
CODE = "def total(items):\n    result = 0\n    for item in items:\n        price = item['price']\n        count = item['count']\n        result = result + price * count\n    return result\n"
TASKS = {"correct a text": f"Copy this text exactly, but write “dollars” instead of “rupees”:\n{DOC}", "change code": f"Write this Python code again, but rename the variable result to amount:\n{CODE}", "tell a story": "Tell a short story about a fisherman and his cat."}
def guess(ids, k):          # what came after the last 3 (or 2) tokens the last time they appeared?
    for m in (3, 2):
        for i in range(len(ids) - m - 1, -1, -1):
            if ids[i:i + m] == ids[-m:]: return ids[i + m:i + m + k]
    return []
def write(m, ids, n, k):
    ids = list(ids); m.reset(); m.eval(ids[:-1]); start, calls, ok = len(ids), 0, 0; t = time.perf_counter()
    while len(ids) - start < n:
        g = guess(ids, k) if k else []; m.n_tokens = len(ids) - 1; m._ctx.kv_cache_seq_rm(0, len(ids) - 1, -1); m.eval([ids[-1]] + g); calls += 1; top = [int(np.argmax(m.scores[len(ids) - 1 + j])) for j in range(len(g) + 1)]; a = 0
        while a < len(g) and g[a] == top[a]: a += 1
        ok += a; ids += g[:a] + [top[a]]
        if m.token_eos() in ids[start:]: ids = ids[:ids.index(m.token_eos(), start)]; break
    return ids[start:start + n], time.perf_counter() - t, calls
if __name__ == "__main__":
    from llama_cpp import Llama; m = Llama(f"{lab.DIR}/qwen3-0.6b-q4.gguf", n_ctx=1024, n_threads=2, logits_all=True, verbose=False); print("task            | alone       | with guesses | faster | large-model calls per 100 tokens | same text?")
    for n, q in TASKS.items():
        ids = m.tokenize(f"<|im_start|>user\n{q} /no_think<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n".encode(), special=True); a, ta, _ = write(m, ids, 120, 0); b, tb, c = write(m, ids, 120, 8); print(f"{n:15} | {len(a) / ta:4.0f} tokens/s | {len(b) / tb:5.0f} tokens/s | {(len(b) / tb) / (len(a) / ta):5.2f}× | {c / len(b) * 100:32.0f} | {a[:len(b)] == b[:len(a)]}")
    d = [(lambda t: (m.reset(), m.eval(ids[:200]), setattr(m, "x", time.perf_counter()), m.eval([5] * k), time.perf_counter() - m.x)[-1])(0) for k in (1, 1, 5, 9)]; print(f"\nchecking 1 token {d[1] * 1000:.0f} ms, 5 at once {d[2] * 1000:.0f} ms, 9 at once {d[3] * 1000:.0f} ms")
