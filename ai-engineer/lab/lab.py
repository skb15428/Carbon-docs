# lab.py: small local models for the experiments in this book. Runs on a laptop CPU (8 GB), no key, no costs.
# Install:  pip install llama-cpp-python onnxruntime tokenizers numpy
# Models from Hugging Face, put into the folder "models" (or set LAB_MODELS), together about 1 GB:
#   models/qwen3-0.6b-q4.gguf     unsloth/Qwen3-0.6B-GGUF, file Qwen3-0.6B-Q4_K_M.gguf          (a language model with 0.6 billion parameters)
#   models/bge/                   Xenova/bge-small-en-v1.5: onnx/model.onnx and tokenizer.json     (search vectors, English)
#   models/minilm/                Xenova/all-MiniLM-L6-v2: the same two files                      (search vectors, English)
#   models/e5/                    Xenova/multilingual-e5-small: onnx/model_quantized.onnx as model.onnx, tokenizer.json   (100 languages)
#   models/reranker/              Xenova/ms-marco-MiniLM-L-6-v2: onnx/model.onnx, tokenizer.json   (reranker)
#   models/whisper/               Systran/faster-whisper-small, all files                          (speech to text; pip install faster-whisper)
#   models/kokoro/                onnx-community/Kokoro-82M-v1.0-ONNX: onnx/model_quantized.onnx as model.onnx, voices.npz   (text to speech; pip install kokoro-onnx)
import hashlib, os, numpy as np
DIR = os.environ.get("LAB_MODELS", "models"); _c = {}
def llm():
    if "llm" not in _c:
        from llama_cpp import Llama
        _c["llm"] = Llama(f"{DIR}/qwen3-0.6b-q4.gguf", n_ctx=8192, n_threads=2, logits_all=False, verbose=False, seed=0)
    return _c["llm"]
def chat(messages, max_tokens=200, temperature=0., think=False, seed=0, **kw):   # one answer of the small model; the same call a second time comes from the disk
    m = [dict(x) for x in messages]; i = max(k for k, x in enumerate(m) if x["role"] == "user"); m[i]["content"] += "" if think else " /no_think"
    key = f"{DIR}/cache/llm-{hashlib.md5(repr((m, max_tokens, temperature, seed, sorted((k, str(v)) for k, v in kw.items()))).encode()).hexdigest()}.txt"
    if os.path.exists(key): t = open(key, encoding="utf8").read()
    else: t = llm().create_chat_completion(m, max_tokens=max_tokens, temperature=temperature, seed=seed, **kw)["choices"][0]["message"]["content"]; os.makedirs(f"{DIR}/cache", exist_ok=True); open(key, "w", encoding="utf8").write(t)
    return t if think else t.split("</think>")[-1].strip()
def ask(prompt, system="", **kw): return chat(([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}], **kw)
def p_yes(prompt, words=("yes", "no")):                                       # how strongly does the model lean towards "yes"? Reads the probabilities of the next word instead of the answer (0 = no, 1 = yes)
    text = f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"; key = f"{DIR}/cache/yes-{hashlib.md5(repr((text, words)).encode()).hexdigest()}.txt"
    if os.path.exists(key): return float(open(key).read())
    m = llm(); m.reset(); m.eval(m.tokenize(text.encode(), special=True)); z = np.ctypeslib.as_array(m._ctx.get_logits(), shape=(m.n_vocab(),)); best = [max(z[m.tokenize(v.encode(), add_bos=False)[0]] for v in (w, w.capitalize())) for w in words]
    p = float(1 / (1 + np.exp(best[1] - best[0]))); os.makedirs(f"{DIR}/cache", exist_ok=True); open(key, "w").write(repr(p)); return p
def _onnx(name):
    if name not in _c:
        import onnxruntime as ort; from tokenizers import Tokenizer
        o = ort.SessionOptions(); o.intra_op_num_threads = 2; o.log_severity_level = 3; o.enable_cpu_mem_arena = False; s = ort.InferenceSession(f"{DIR}/{name}/model.onnx", o, providers=["CPUExecutionProvider"]); t = Tokenizer.from_file(f"{DIR}/{name}/tokenizer.json"); t = t.compile() if hasattr(t, "compile") else t; _c[name] = s, t, [i.name for i in s.get_inputs()]
    return _c[name]
def _run(name, pairs, batch):
    s, t, names = _onnx(name); out = []; pid = 1 if name == "e5" else 0
    try: from tokenizers import Padding, Truncation; kw = {"padding": Padding(pad_id=pid), "truncation": Truncation(512)}
    except ImportError: t.enable_truncation(512); t.enable_padding(pad_id=pid); kw = {}                                                                      # tokenizers before version 1.0
    for i in range(0, len(pairs), batch):
        e = t.encode_batch(pairs[i:i + batch], **kw); f = {"input_ids": [x.ids for x in e], "attention_mask": [x.attention_mask for x in e], "token_type_ids": [x.type_ids for x in e]}; f = {k: np.array(v, dtype=np.int64) for k, v in f.items() if k in names}; out.append((s.run(None, f)[0], f["attention_mask"]))
    return out
def embed(texts, model="bge", kind="passage", batch=16):                     # returns one vector of length 1 per text; results are kept on disk, so a second run takes no time
    key = f"{DIR}/cache/{model}-{kind}-{hashlib.md5(repr(list(texts)).encode()).hexdigest()}.npy"
    if os.path.exists(key): return np.load(key)
    pre = {"bge": {"query": "Represent this sentence for searching relevant passages: ", "passage": ""}, "minilm": {"query": "", "passage": ""}, "e5": {"query": "query: ", "passage": "passage: "}}[model][kind]; v = []
    for h, m in _run(model, [pre + x for x in texts], batch): v.append(h[:, 0] if model == "bge" else (h * m[..., None]).sum(1) / m.sum(1)[:, None])
    v = np.concatenate(v); v = (v / np.linalg.norm(v, axis=1, keepdims=True)).astype(np.float32); os.makedirs(f"{DIR}/cache", exist_ok=True); np.save(key, v); return v
def rerank(question, texts, batch=16): return np.concatenate([h[:, 0] for h, _ in _run("reranker", [(question, t) for t in texts], batch)])

def speak(text, voice="af_heart", speed=1.0):                                 # text to speech: returns (samples as float32, 24000 per second); kept on disk
    key = f"{DIR}/cache/say-{hashlib.md5(repr((text, voice, speed)).encode()).hexdigest()}.npy"
    if not os.path.exists(key):
        if "tts" not in _c: from kokoro_onnx import Kokoro; _c["tts"] = Kokoro(f"{DIR}/kokoro/model.onnx", f"{DIR}/kokoro/voices.npz")
        a, _ = _c["tts"].create(text, voice=voice, speed=speed, lang="en-us"); np.save(key, np.asarray(a, np.float32))
    return np.load(key), 24000
def hear(audio, rate=24000, lang="en", words=False, prompt=None, beam=1):     # speech to text: list of (start, end, text) in seconds, with words=True one entry per word
    audio = np.asarray(audio, np.float32); key = f"{DIR}/cache/hear-{hashlib.md5(audio.tobytes() + repr((rate, lang, words, prompt, beam)).encode()).hexdigest()}.txt"
    if os.path.exists(key): return eval(open(key, encoding="utf8").read())
    if rate != 16000: n = int(len(audio) * 16000 / rate); f = np.fft.rfft(audio); audio = np.fft.irfft(f[:n // 2 + 1], n).astype(np.float32) * n / len(f) / 2 if rate > 16000 else np.interp(np.arange(n) * rate / 16000, np.arange(len(audio)), audio).astype(np.float32)     # down to 16,000 samples per second
    if "stt" not in _c: from faster_whisper import WhisperModel; _c["stt"] = WhisperModel(f"{DIR}/whisper", device="cpu", compute_type="int8", cpu_threads=2)
    S = list(_c["stt"].transcribe(audio, language=lang, beam_size=beam, word_timestamps=words, initial_prompt=prompt)[0]); out = [(round(float(w.start), 2), round(float(w.end), 2), w.word.strip()) for s in S for w in s.words] if words else [(round(s.start, 2), round(s.end, 2), s.text.strip()) for s in S]
    open(key, "w", encoding="utf8").write(repr(out)); return out
