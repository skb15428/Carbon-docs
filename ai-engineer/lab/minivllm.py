# minivllm.py: the core idea of vLLM in about 120 lines, on llama.cpp: up to N answers share every step (continuous batching), new questions join at the next step, finished ones leave at once. Engine plus an OpenAI-style streaming server. Used by build B19.
import asyncio, ctypes, json, os, queue, threading, time
import numpy as np
import llama_cpp as L

DIR = os.environ.get("LAB_MODELS", "/home/claude/models")

@L.llama_log_callback
def _quiet(level, text, user_data): pass                 # keep llama.cpp's own messages out of the output
L.llama_log_set(_quiet, ctypes.c_void_p())

class Engine:
    """Holds the model and N seats. Each step: new questions are read in (prefill), every seated answer gets one more word (decode)."""
    def __init__(self, model="qwen3-0.6b-q4.gguf", seats=8, ctx_per_seat=1024, threads=2):
        L.llama_backend_init()
        mp = L.llama_model_default_params()
        self.model = L.llama_model_load_from_file(f"{DIR}/{model}".encode(), mp)
        cp = L.llama_context_default_params()
        cp.n_ctx, cp.n_seq_max, cp.n_batch, cp.n_ubatch = seats * ctx_per_seat, seats, 4096, 512
        cp.n_threads = cp.n_threads_batch = threads
        self.ctx = L.llama_init_from_model(self.model, cp)
        self.vocab = L.llama_model_get_vocab(self.model); self.nv = L.llama_vocab_n_tokens(self.vocab)
        self.mem = L.llama_get_memory(self.ctx)
        self.batch = L.llama_batch_init(4096, 0, seats)
        self.seats, self.free = seats, list(range(seats))
        self.waiting, self.running = queue.Queue(), {}          # running: seat -> request
        self.steps, self.step_log = 0, []                       # (seats busy, words read in, seconds) per step

    def tokenize(self, text):
        buf = (L.llama_token * (len(text) + 16))()
        n = L.llama_tokenize(self.vocab, text.encode(), len(text.encode()), buf, len(buf), True, True)
        return list(buf[:n])

    def piece(self, tok):
        buf = ctypes.create_string_buffer(64)
        n = L.llama_token_to_piece(self.vocab, tok, buf, 64, 0, False)
        return buf.raw[:n].decode("utf-8", "replace")

    def submit(self, prompt, max_tokens, on_piece):
        """on_piece(text or None) is called for every new word, and with None at the end."""
        self.waiting.put({"ids": self.tokenize(prompt), "max": max_tokens, "out": 0, "cb": on_piece, "t": time.time()})

    def _add(self, tok, pos, seat, want):
        b = self.batch; i = b.n_tokens
        b.token[i], b.pos[i], b.n_seq_id[i], b.logits[i] = tok, pos, 1, want
        b.seq_id[i][0] = seat; b.n_tokens = i + 1

    def step(self):
        """One step for everyone. Returns False when there was nothing to do."""
        self.batch.n_tokens = 0; rows = []; read = 0
        while self.free and not self.waiting.empty():           # seat new questions: their whole question goes into this step
            r = self.waiting.get(); seat = self.free.pop(0); r["seat"], r["pos"] = seat, 0
            for k, t in enumerate(r["ids"]): self._add(t, k, seat, k == len(r["ids"]) - 1)
            r["pos"] = len(r["ids"]); read += len(r["ids"]); rows.append((r, self.batch.n_tokens - 1)); self.running[seat] = r
        for seat, r in self.running.items():                    # one more word for every answer already being written
            if "last" in r:
                self._add(r["last"], r["pos"], seat, True); r["pos"] += 1; rows.append((r, self.batch.n_tokens - 1))
        if not rows: return False
        t = time.time()
        if L.llama_decode(self.ctx, self.batch) != 0: raise RuntimeError("decode failed (out of space?)")
        for r, j in rows:                                       # pick the most likely next word for each seat (greedy)
            logits = np.ctypeslib.as_array(L.llama_get_logits_ith(self.ctx, j), shape=(self.nv,))
            tok = int(logits.argmax()); r["last"] = tok; r["out"] += 1
            done = r["out"] >= r["max"] or L.llama_vocab_is_eog(self.vocab, tok)
            r["cb"](None if done and L.llama_vocab_is_eog(self.vocab, tok) else self.piece(tok))
            if done:                                            # leave at once, and give the seat back
                if not L.llama_vocab_is_eog(self.vocab, tok): r["cb"](None)
                L.llama_memory_seq_rm(self.mem, r["seat"], -1, -1); del self.running[r["seat"]]; self.free.append(r["seat"])
        self.steps += 1; self.step_log.append((len(rows), read, time.time() - t))
        return True

    def close(self):
        L.llama_batch_free(self.batch); L.llama_free(self.ctx); L.llama_model_free(self.model)

    def run_forever(self):
        while True:
            if not self.step(): time.sleep(0.002)

def prompt(text):
    return f"<|im_start|>user\n{text}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"

def serve(engine, port):
    """An OpenAI-style /v1/completions endpoint that streams, in a thread. The engine runs in another thread."""
    import uvicorn
    from starlette.applications import Starlette
    from starlette.responses import JSONResponse, StreamingResponse
    from starlette.routing import Route
    async def completions(request):
        body = await request.json(); loop = asyncio.get_running_loop(); q = asyncio.Queue()
        engine.submit(body["prompt"], body.get("max_tokens", 32), lambda p: loop.call_soon_threadsafe(q.put_nowait, p))
        async def gen():
            while (p := await q.get()) is not None:
                yield "data: " + json.dumps({"choices": [{"text": p}]}) + "\n\n"
            yield "data: [DONE]\n\n"
        return StreamingResponse(gen(), media_type="text/event-stream")
    async def models(request): return JSONResponse({"data": [{"id": "qwen3-0.6b"}]})
    app = Starlette(routes=[Route("/v1/completions", completions, methods=["POST"]), Route("/v1/models", models)])
    threading.Thread(target=engine.run_forever, daemon=True).start()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started: time.sleep(0.05)
    return f"http://127.0.0.1:{port}", server

if __name__ == "__main__":                                      # python3 minivllm.py PORT SEATS
    import sys
    url, _ = serve(Engine(seats=int(sys.argv[2]), ctx_per_seat=512), int(sys.argv[1]))
    while True: time.sleep(3600)
