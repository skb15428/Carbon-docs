# Purpose: see what more seats buy (more words a second in total, fewer for each user) and what fewer bits buy (smaller, faster, a little or a lot worse), on the same small model.
import os, time, statistics as st, warnings, numpy as np, torch
from llama_cpp import Llama
from minivllm import Engine, prompt
import shop
warnings.filterwarnings("ignore"); torch.set_num_threads(2)
DIR = os.environ.get("LAB_MODELS", "/home/claude/models")

print("1) seats on our batching engine (4-bit model, 32 pieces each, all users arrive together)")
print(" seats | one step | each user | all users | same answer as alone")
qs = [q for q, *_ in shop.Q] * 2
e = Engine(seats=16, ctx_per_seat=512); alone = None
for b in (1, 2, 4, 8, 16):
    outs = {k: [] for k in range(b)}
    for k in range(b): e.submit(prompt(qs[k]), 32, (lambda k: lambda p: outs[k].append(p))(k))
    e.step_log = []
    while e.step(): pass
    step = st.median(t for n, read, t in e.step_log if read == 0 and n == b)     # steps where all b were writing
    text = ["".join(x for x in outs[k] if x) for k in range(b)]
    if alone is None: alone = [text[0]]
    same = "" if b == 1 else f"{sum(t == a for t, a in zip(text, alone)) if b <= len(alone) else '-'}"
    if b == 1:                                                          # one by one, to know each answer when alone
        for k in range(1, 16):
            o = []; e.submit(prompt(qs[k]), 32, o.append)
            while e.step(): pass
            alone.append("".join(x for x in o if x))
    print(f"  {b:3}  | {step*1000:5.0f} ms | {1/step:5.1f} pieces/s | {b/step:5.1f} pieces/s | {same if b > 1 else 'n/a'}{'/'+str(b) if b > 1 else ''}")
e.close()

text = " ".join(d[3] for d in list(shop.DOCS.values())[:6])
def surprise_llama(f):
    m = Llama(f"{DIR}/{f}", n_ctx=1024, n_threads=2, logits_all=True, verbose=False)
    ids = m.tokenize(text.encode())[:800]; m.reset(); m.eval(ids); nll = []
    for i in range(len(ids) - 1):                                # one row at a time, to keep memory small
        row = m.scores[i].astype(np.float64); row -= row.max(); nll.append(np.log(np.exp(row).sum()) - row[ids[i+1]])
    speeds = []
    for _ in range(3):                                           # three times, keep the middle one: this machine is noisy
        m.reset(); n = 0
        for _ in m.generate(m.tokenize(prompt("Describe a good kettle.").encode()), temp=0):
            n += 1
            if n == 1: t1 = time.time()
            if n == 65: break
        speeds.append(64 / (time.time() - t1))
    del m
    return sorted(speeds)[1], np.exp(np.mean(nll))

print("\n2) fewer bits (one user; surprise on 800 pieces of shop text, lower is better)")
print(" format                         | size     | pieces/s | surprise")
for f, name in (("qwen3-0.6b-q4.gguf", "llama.cpp 4-bit (Q4_K_M)"), ("qwen3-0.6b-q3.gguf", "llama.cpp 3-bit (Q3_K_M)"), ("qwen3-0.6b-q2.gguf", "llama.cpp 2-bit (Q2_K)")):
    s, p = surprise_llama(f); print(f" {name:30} | {os.path.getsize(f'{DIR}/{f}')/2**20:4.0f} MB | {s:6.1f}  | {p:6.2f}")

from transformers import AutoModelForCausalLM, AutoTokenizer
tok = AutoTokenizer.from_pretrained(DIR, gguf_file="qwen3-0.6b-q4.gguf")
model = AutoModelForCausalLM.from_pretrained(DIR, gguf_file="qwen3-0.6b-q4.gguf", dtype=torch.float32).eval()   # the 4-bit file unpacked into ordinary 32-bit numbers
def surprise_torch(m):
    ids = tok(text, return_tensors="pt").input_ids[:, :800]; sp = []
    with torch.no_grad():
        nll = torch.nn.functional.cross_entropy(m(ids).logits[0, :-1], ids[0, 1:]).item()
        x = tok([prompt("Describe a good kettle.")], return_tensors="pt"); m.generate(**x, max_new_tokens=2)
        for _ in range(3):
            t = time.time(); m.generate(**x, max_new_tokens=33, min_new_tokens=33, do_sample=False); sp.append(32 / (time.time() - t))
    return sorted(sp)[1], np.exp(nll)
s, p = surprise_torch(model); print(f" {'PyTorch 32-bit, unpacked':30} | {sum(t.numel()*4 for t in model.parameters())/2**20:4.0f} MB | {s:6.1f}  | {p:6.2f}")
torch.ao.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8, inplace=True)   # 8 bits, one scale per weight matrix
s, p = surprise_torch(model); print(f" {'PyTorch 8-bit, one scale':30} | {'':4}    | {s:6.1f}  | {p:6.2f}")
