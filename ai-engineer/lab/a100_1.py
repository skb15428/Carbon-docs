# Purpose: a voice agent from three parts, built for real: listen (Whisper), think (tiny language model), speak (Kokoro). Measured on this laptop: how long does each part take, and what does it bring to speak the first sentence while the second is still being written?
import time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import lab
Q = ["How long do I have to return a kettle?", "What does shipping to Ladakh cost?", "Can I pay cash when the parcel comes?", "Does the warranty cover the glass jar?"]
R = 24000; _m = {}
def listen(a):          # ear and mouth run in a process of their own, so that the three models don't get in each other's way
    if "ear" not in _m: from faster_whisper import WhisperModel; _m["ear"] = WhisperModel(f"{lab.DIR}/whisper", device="cpu", compute_type="int8", cpu_threads=2); list(_m["ear"].transcribe(np.zeros(16000, np.float32), language="en")[0])
    t = time.perf_counter(); x = np.interp(np.arange(int(len(a) * 16000 / R)) * R / 16000, np.arange(len(a)), a).astype(np.float32); s = " ".join(s.text.strip() for s in _m["ear"].transcribe(x, language="en", beam_size=1)[0]); return s, time.perf_counter() - t
def say(text):
    if "voice" not in _m: from kokoro_onnx import Kokoro; _m["voice"] = Kokoro(f"{lab.DIR}/kokoro/model.onnx", f"{lab.DIR}/kokoro/voices.npz"); _m["voice"].create("Hello.", voice="af_heart")
    t = time.perf_counter(); a, r = _m["voice"].create(text, voice="af_heart"); return len(a) / r, time.perf_counter() - t
def find(q): from rag import search, sources; return sources(search(q, 2))
def think(q, S):          # returns the answer, the time until the first sentence is complete, and until everything is there
    llm = lab.llm(); m = [{"role": "system", "content": "You are the assistant of the shop Kaveri Home on the telephone. Answer only from the sources."}, {"role": "user", "content": f"Sources:\n{S}\n\nQuestion: {q}\nAnswer in one short sentence with the exact numbers. Then ask politely if you can help with anything else. /no_think"}]; t = time.perf_counter(); text = ""; first = None
    for c in llm.create_chat_completion(m, max_tokens=60, temperature=0., stream=True):
        text += c["choices"][0]["delta"].get("content", ""); clean = text.split("</think>")[-1].strip() if "</think>" in text or not text.lstrip().startswith("<") else ""
        if first is None and any(p in clean[8:] for p in (". ", "? ", "! ", ".\n")): first = time.perf_counter() - t
    d = time.perf_counter() - t; return clean, first or d, d
if __name__ == "__main__":
    rows = []
    with ProcessPoolExecutor(1, get_context("spawn")) as other:
        for q in Q:
            a = lab.speak(q, "bm_george")[0]; heard, l = other.submit(listen, a).result(); text, first, all_ = think(heard, other.submit(find, heard).result()); cut = next((i + 9 for i, c in enumerate(text[8:]) if c in ".?!" and text[i + 9:i + 10] in (" ", "\n", "")), len(text)); _, v1 = other.submit(say, text[:cut]).result(); _, v2 = other.submit(say, text).result()
            rows.append((l, all_, v2, l + all_ + v2, l + first + v1)); print(f"customer: {q}\n  heard:  {heard}\n  answer: {' '.join(text.split())}")
    A = np.mean(rows, 0); print(f"\non a laptop without a graphics card, average of {len(Q)}:\n  listen {A[0]:.1f} s + think {A[1]:.1f} s + speak {A[2]:.1f} s = {A[3]:.1f} s until the first sound\n  first sentence at once, the rest afterwards: {A[4]:.1f} s")
