# Purpose: step 3: quantize and serve. The adapter goes to llama.cpp two ways: as a separate GGUF adapter on the 4-bit base, and merged into the weights, written as a 16-bit GGUF file, then quantized to 8 and 4 bits with llama.cpp's own quantizer. Does the served model say what the trained one said? How big, how fast, how good is each? Then one request to an OpenAI-style server.
import json, os, time, warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
from openai import OpenAI
from lab import DIR
from llmserve import start, stop
from llama_cpp.llama_grammar import json_schema_to_gbnf
from refund_tune import SCHEMA, SHORT, TEST, adapter_to_gguf, as_trained, gen, merge_to_gguf, quantize, read, score
A, LOG = f"{DIR}/refund-lora", f"{DIR}/refund-lora/log.json"; F = {k: f"{DIR}/refund-{k}.gguf" for k in ("adapter", "f16", "q8_0", "q4_k_m")}
mb = lambda p: os.path.getsize(p) / 2**20
if not all(map(os.path.exists, F.values())):                                  # written once; a second run reuses the files (and their cached answers)
    t = time.time(); n = adapter_to_gguf(A, F["adapter"]); ta = time.time() - t; t = time.time(); merge_to_gguf(A, F["f16"]); tm = time.time() - t
    tq = {k: quantize(F["f16"], F[k], k) for k in ("q8_0", "q4_k_m")}; json.dump({"n": n, "adapter_s": ta, "merge_s": tm, "quant_s": tq}, open(f"{DIR}/refund-make.json", "w"))
mk = json.load(open(f"{DIR}/refund-make.json"))
print(f"adapter → GGUF: {mk['n']} weight pairs, {mb(F['adapter']):.0f} MB, {mk['adapter_s']:.1f} s;  merged → 16-bit GGUF: {mb(F['f16']):,.0f} MB, {mk['merge_s']:.0f} s;  quantized: " + ", ".join(f"{k} {mb(F[k]):.0f} MB in {s:.0f} s" for k, s in mk["quant_s"].items()))
def parse(t):
    try: return json.loads(t)
    except ValueError: return None
torch_out = json.load(open(LOG))["torch_test"]; same = {}
for name, kw in (("the chat template, no grammar", {"grammar": False}), ("the exact training text, no grammar", {"raw": True, "grammar": False}), ("the training text + JSON grammar", {"raw": True})):
    R = [read(t[0], lora=F["adapter"], **kw) for t in TEST]; same[name] = sum(r[0] == parse(p) for r, p in zip(R, torch_out))
    print(f"same answer as the trained model in PyTorch (4-bit base + adapter in llama.cpp), {name}: {same[name]:2} of 36; valid JSON {sum(r[0] is not None for r in R)} of 36; {sum(r[1] for r in R) / 36:.2f} s a message")
print("  the chat template leaves out the empty thinking block that training put before every answer, so the model writes it itself and often drops '</think>'\n")
G = gen(1200, 1); V = gen(150, 2, avoid=[g[0] for g in G]); rows = {}
for name, kw, size in (("base 4-bit, short prompt (before)", {}, mb(f"{DIR}/qwen3-0.6b-q4.gguf")), ("base 4-bit + adapter", {"lora": F["adapter"], "raw": True}, mb(f"{DIR}/qwen3-0.6b-q4.gguf") + mb(F["adapter"])),
                       ("merged, 16-bit", {"model": F["f16"], "raw": True}, mb(F["f16"])), ("merged, 8-bit (q8_0)", {"model": F["q8_0"], "raw": True}, mb(F["q8_0"])), ("merged, 4-bit (q4_k_m)", {"model": F["q4_k_m"], "raw": True}, mb(F["q4_k_m"]))):
    te, va = score(TEST, **kw), score(V, **kw); rows[name] = {"test": te, "val": va, "mb": size}
    print(f"{name:34} {size:6,.0f} MB   test {te['all']:2} of 36   val {va['all']:3} of 150   {te['s']:.2f} s a message (p95 {te['p95']:.2f}), {te['tokens_in']:.0f} tokens in")
from gguf import GGUFReader
from gguf.quants import dequantize
from refund_tune import lora_pairs
P, alpha, r = lora_pairs(A); W = {k: {t.name: t for t in GGUFReader(F[k] if k in F else f"{DIR}/qwen3-0.6b-q4.gguf").tensors} for k in ("base", "q8_0", "q4_k_m")}; d, kept = [], {"q8_0": [], "q4_k_m": []}
for nm in ("blk.5.attn_q.weight", "blk.14.ffn_up.weight", "blk.25.ffn_down.weight"):
    w = lambda k: dequantize(W[k][nm].data, W[k][nm].tensor_type).astype("float32"); dl = P[nm]["B"] @ P[nm]["A"] * alpha / r; d.append(abs(dl).mean())
    for k in kept: kept[k].append(float(((w(k) - w("base")) * dl).sum() / (dl * dl).sum()))          # how much of the fine-tune's change is still in the quantized weights (1 = all of it)
print(f"\nwhy 4 bits lost it: the base weights were already 4-bit values, and the fine-tune moved them by {sum(d) / 3:.5f} on average, too little to reach the next 4-bit value;\n  so rounding to 4 bits put them back: {sum(kept['q4_k_m']) / 3:.0%} of the change kept, against {sum(kept['q8_0']) / 3:.0%} at 8 bits (three of the changed weight matrices)")
p, url, secs = start(os.path.basename(F["q8_0"]), port=8035)                # the same idea as, on a GPU:  vllm serve ./refund-merged   or, base and adapter apart:  vllm serve Qwen/Qwen3-0.6B --enable-lora --lora-modules refunds=./refund-lora
try:
    c = OpenAI(base_url=url + "/v1", api_key="none"); t = time.time(); msg = "The toaster from order 4411 stopped heating after a week, can I return it?"
    r = c.completions.create(model="refunds", prompt=as_trained(SHORT, msg), temperature=0, max_tokens=48, extra_body={"grammar": json_schema_to_gbnf(json.dumps(SCHEMA))})          # the training text, not the chat template
    print(f"\nOpenAI-style server with the 8-bit merged model: started in {secs:.1f} s; “{msg}”\n  → {r.choices[0].text.strip()}  ({time.time() - t:.2f} s, {r.usage.prompt_tokens} tokens in)")
finally: stop(p)
json.dump(rows, open("/tmp/b35/variants.json", "w"), indent=1)
