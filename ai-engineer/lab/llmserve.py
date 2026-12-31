# llmserve.py: start and stop a real OpenAI-style server for the small open model (llama.cpp), and measure one streamed answer: time to the first word, time between words. Used by build B19.
import json, os, socket, subprocess, sys, time
import httpx, psutil

DIR = os.environ.get("LAB_MODELS", "/home/claude/models")

def start(model="qwen3-0.6b-q4.gguf", port=8019, ctx=4096, threads=2, extra=()):
    """Start the server as its own process; return (process, base url, seconds until it answered)."""
    try:
        httpx.get(f"http://127.0.0.1:{port}/v1/models", timeout=1); raise RuntimeError(f"port {port} is already in use")
    except httpx.HTTPError: pass
    t = time.time()
    p = subprocess.Popen([sys.executable, "-m", "llama_cpp.server", "--model", f"{DIR}/{model}", "--port", str(port),
                          "--n_ctx", str(ctx), "--n_threads", str(threads), "--n_threads_batch", str(threads), "--verbose", "False", "--interrupt_requests", "False", *extra],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    while True:
        try:
            if httpx.get(url + "/v1/models", timeout=1).status_code == 200: break
        except Exception: pass
        if p.poll() is not None: raise RuntimeError("server stopped while starting")
        time.sleep(0.2)
    return p, url, time.time() - t

def start_mini(seats=8, port=8030):
    """Our own batching server (minivllm.py) as its own process; same answers format as the llama.cpp server."""
    here = os.path.dirname(os.path.abspath(__file__)); t = time.time()
    p = subprocess.Popen([sys.executable, f"{here}/minivllm.py", str(port), str(seats)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    while True:
        try:
            if httpx.get(url + "/v1/models", timeout=1).status_code == 200: break
        except Exception: pass
        if p.poll() is not None: raise RuntimeError("server stopped while starting")
        time.sleep(0.2)
    return p, url, time.time() - t

def memory_mb(p):
    return psutil.Process(p.pid).memory_info().rss / 2**20

def stop(p):
    p.terminate()
    try: p.wait(10)
    except subprocess.TimeoutExpired: p.kill()

def prompt(text):
    """The chat format of the model, with its thinking switched off, as one plain prompt."""
    return f"<|im_start|>user\n{text}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"

def stream(url, text, max_tokens=32, client=None):
    """One streamed answer. Returns dict: ttft (s), gaps between pieces (s), pieces, total (s), text."""
    body = {"prompt": prompt(text), "max_tokens": max_tokens, "temperature": 0, "stream": True, "seed": 0}
    c = client or httpx.Client(timeout=None)
    t0 = time.time(); times = []; out = []
    with c.stream("POST", url + "/v1/completions", json=body) as r:
        for line in r.iter_lines():
            if not line.startswith("data: ") or line == "data: [DONE]": continue
            piece = json.loads(line[6:])["choices"][0].get("text", "")
            times.append(time.time()); out.append(piece)
    gaps = [b - a for a, b in zip(times, times[1:])]
    return {"ttft": times[0] - t0, "gaps": gaps, "pieces": len(times), "total": times[-1] - t0, "text": "".join(out)}

async def astream(url, text, max_tokens=32, client=None):
    """The same as stream(), for many requests at once (asyncio)."""
    body = {"prompt": prompt(text), "max_tokens": max_tokens, "temperature": 0, "stream": True, "seed": 0}
    t0 = time.time(); times = []
    async with client.stream("POST", url + "/v1/completions", json=body) as r:
        async for line in r.aiter_lines():
            if line.startswith("data: ") and line != "data: [DONE]" and json.loads(line[6:])["choices"][0].get("text"): times.append(time.time())
    return {"start": t0, "ttft": times[0] - t0, "total": times[-1] - t0, "pieces": len(times)}

def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); n = s.getsockname()[1]; s.close(); return n
