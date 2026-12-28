# Purpose: measuring a language model properly: time to the first token, time per further token, total time. Really measured with the tiny model on this laptop: how do the two change with the length of the question and of the answer?
import time, numpy as np
import lab
def measure(prompt_tokens, out, llm, text="The shop sells kettles and mixers, and it ships them to every part of the country within a few days. "):
    llm.reset(); llm._ctx.kv_cache_clear() if hasattr(llm._ctx, "kv_cache_clear") else None; ids = (llm.tokenize(text.encode()) * 400)[:prompt_tokens]; t0 = time.perf_counter(); T = []
    for i, _ in enumerate(llm.generate(ids, temp=0., reset=True)):
        T.append(time.perf_counter() - t0)
        if i + 1 >= out: break
    return T[0], np.diff(T)
if __name__ == "__main__":
    llm = lab.llm(); measure(64, 4, llm); print("question  | first token after | then per token | reading speed, tokens/s | writing speed")
    for n in (50, 200, 800, 3200): f, d = measure(n, 24, llm); print(f"{n:5} tok | {f:14.2f} s | {np.median(d) * 1000:11.0f} ms | {n / f:23.0f} | {1 / np.median(d):.0f} tokens/s")
    f, d = measure(800, 24, llm); g = np.median(d); print(f"\ntotal time = first token + (length − 1) × time per token\nafter a question of 800 tokens:"); [print(f"  answer of {m:4} tokens: {f:.1f} + {m - 1} × {g:.3f} = {f + (m - 1) * g:5.1f} s, first token = {f / (f + (m - 1) * g):.0%} of it") for m in (20, 100, 500)]
    print(f"\nreading is {800 / f * g:.0f} times faster per token than writing")
