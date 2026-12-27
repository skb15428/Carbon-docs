# lab.py: small local models for the experiments in this book. Runs on a laptop CPU (8 GB), no key, no costs.
# Install:  pip install llama-cpp-python onnxruntime tokenizers numpy
# Models from Hugging Face, put into the folder "models" (or set LAB_MODELS), together about 1 GB:
#   models/qwen3-0.6b-q4.gguf     unsloth/Qwen3-0.6B-GGUF, file Qwen3-0.6B-Q4_K_M.gguf          (a language model with 0.6 billion parameters)
#   models/bge/                   Xenova/bge-small-en-v1.5: onnx/model.onnx and tokenizer.json     (search vectors, English)
#   models/minilm/                Xenova/all-MiniLM-L6-v2: the same two files                      (search vectors, English)
#   models/e5/                    Xenova/multilingual-e5-small: onnx/model_quantized.onnx as model.onnx, tokenizer.json   (100 languages)
#   models/reranker/              Xenova/ms-marco-MiniLM-L-6-v2: onnx/model.onnx, tokenizer.json   (reranker)
import hashlib, os, numpy as np
DIR = os.environ.get("LAB_MODELS", "models"); _c = {}
def llm():
    if "llm" not in _c:
        from llama_cpp import Llama
        _c["llm"] = Llama(f"{DIR}/qwen3-0.6b-q4.gguf", n_ctx=8192, n_threads=2, logits_all=False, verbose=False, seed=0)
    return _c["llm"]
def ask(prompt, system="", max_tokens=200, temperature=0., think=False, **kw):
    m = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt + ("" if think else " /no_think")}]
    r = llm().create_chat_completion(m, max_tokens=max_tokens, temperature=temperature, **kw); t = r["choices"][0]["message"]["content"]
    return t if think else t.split("</think>")[-1].strip()
def _onnx(name):
    if name not in _c:
        import onnxruntime as ort; from tokenizers import Tokenizer
        o = ort.SessionOptions(); o.intra_op_num_threads = 2; o.log_severity_level = 3; o.enable_cpu_mem_arena = False; s = ort.InferenceSession(f"{DIR}/{name}/model.onnx", o, providers=["CPUExecutionProvider"]); t = Tokenizer.from_file(f"{DIR}/{name}/tokenizer.json"); t = t.compile(); _c[name] = s, t, [i.name for i in s.get_inputs()]
    return _c[name]
def _run(name, pairs, batch):
    from tokenizers import Padding, Truncation
    s, t, names = _onnx(name); out = []; pad, cut = Padding(pad_id=1 if name == "e5" else 0), Truncation(512)
    for i in range(0, len(pairs), batch):
        e = t.encode_batch(pairs[i:i + batch], padding=pad, truncation=cut); f = {"input_ids": [x.ids for x in e], "attention_mask": [x.attention_mask for x in e], "token_type_ids": [x.type_ids for x in e]}; f = {k: np.array(v, dtype=np.int64) for k, v in f.items() if k in names}; out.append((s.run(None, f)[0], f["attention_mask"]))
    return out
def embed(texts, model="bge", kind="passage", batch=16):                     # returns one vector of length 1 per text; results are kept on disk, so a second run takes no time
    key = f"{DIR}/cache/{model}-{kind}-{hashlib.md5(repr(list(texts)).encode()).hexdigest()}.npy"
    if os.path.exists(key): return np.load(key)
    pre = {"bge": {"query": "Represent this sentence for searching relevant passages: ", "passage": ""}, "minilm": {"query": "", "passage": ""}, "e5": {"query": "query: ", "passage": "passage: "}}[model][kind]; v = []
    for h, m in _run(model, [pre + x for x in texts], batch): v.append(h[:, 0] if model == "bge" else (h * m[..., None]).sum(1) / m.sum(1)[:, None])
    v = np.concatenate(v); v = (v / np.linalg.norm(v, axis=1, keepdims=True)).astype(np.float32); os.makedirs(f"{DIR}/cache", exist_ok=True); np.save(key, v); return v
def rerank(question, texts, batch=16): return np.concatenate([h[:, 0] for h, _ in _run("reranker", [(question, t) for t in texts], batch)])
