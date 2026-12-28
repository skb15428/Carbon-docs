# Purpose: the notes (KV cache) can be rounded as well, independently of the weights. The tiny model with notes in 16, 8 and 4 bits: how much memory, how surprised is it by a text (perplexity), and does it still write the same answers?
import gc, numpy as np
from lab import DIR
from shop import passages
KIND = {"16 bits": 1, "8 bits": 8, "4 bits": 2}          # numbers of the formats in llama.cpp
def rss(): return int(open("/proc/self/statm").read().split()[1]) * 4096 / 1e6
def load(kind, n=3072, file="qwen3-0.6b-q4.gguf", logits=True): from llama_cpp import Llama; return Llama(f"{DIR}/{file}", n_ctx=n, n_threads=2, n_batch=256, logits_all=logits, flash_attn=True, type_k=KIND[kind], type_v=KIND[kind], verbose=False)
def surprise(m, text, n):          # perplexity: “between how many equally likely words does it hesitate?”, and its favourite word at each place
    ids = m.tokenize(text.encode())[:n]; m.reset(); m.eval(ids); z = m.scores[:len(ids) - 1]; top = z.argmax(1); L = 0.
    for i in range(0, len(z), 256): b = z[i:i + 256].astype(np.float64); b = b - b.max(1, keepdims=True); L += -(b[np.arange(len(b)), ids[i + 1:i + 1 + len(b)]] - np.log(np.exp(b).sum(1))).sum()
    return float(np.exp(L / len(z))), top
TEXT = "\n\n".join(f"{h}\n{t}" for _, _, h, t in passages())
if __name__ == "__main__":
    print("notes in | memory for 32,768 tokens | perplexity over 3,000 tokens | same favourite word | the answer"); first = None
    for k in KIND:
        a = rss(); m = load(k, 32768, logits=False); m.eval([1] * 8); mem = rss() - a; m.close(); del m; gc.collect(); m = load(k); p, top = surprise(m, TEXT, 3000); m.reset(); out = m("Question: Name three things you can do with a kettle.\nAnswer:", max_tokens=24, temperature=0.)["choices"][0]["text"].strip().replace("\n", " "); first = first if first is not None else top; print(f"{k:8} | {mem:21,.0f} MB | {p:28.2f} | {(top == first).mean():19.1%} | {out[:70]}"); m.close(); del m; gc.collect()
