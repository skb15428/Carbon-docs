# Purpose: how a Whisper-style model works: from the sound wave to a picture of the sound, from there to text. Calculates the picture (mel spectrogram) by hand and then measures how long the model needs for short and long recordings. Why does a two-second word cost nearly as much as half a minute?
import time, numpy as np
from lab import speak
from voices import LINES
a, rate = speak(LINES[0]); print(f"“{LINES[0]}”\n{len(a) / rate:.1f} seconds, {len(a):,} numbers (sound pressure, {rate:,} a second)")
x = np.interp(np.arange(int(len(a) * 16000 / rate)) * rate / 16000, np.arange(len(a)), a); win, hop = 400, 160; F = np.stack([x[i:i + win] * np.hanning(win) for i in range(0, len(x) - win, hop)]); S = np.abs(np.fft.rfft(F)) ** 2
mel = lambda f: 2595 * np.log10(1 + f / 700); edge = 700 * (10 ** (np.linspace(0, mel(8000), 82) / 2595) - 1); f = np.fft.rfftfreq(win, 1 / 16000); B = np.stack([np.clip(np.minimum((f - lo) / (mid - lo), (hi - f) / (hi - mid)), 0, None) for lo, mid, hi in zip(edge, edge[1:], edge[2:])]); M = np.log10(np.maximum(S @ B.T, 1e-10))
print(f"picture of the sound: {M.shape[0]} columns (one every 10 ms) × {M.shape[1]} rows (pitches, spaced as the ear hears them)\nWhisper always fills up to 30 seconds: 3,000 × 80 → every 2 columns become a token → 1,500 sound tokens for the encoder")
rows = M[:, ::16].T[::-1]; lo, hi = np.quantile(M, .3), M.max(); print("\n" + "\n".join("  " + "".join(" .:-=+*#"[int(np.clip((v - lo) / (hi - lo), 0, .999) * 8)] for v in r[::4]) for r in rows) + "\n  low pitches at the bottom, time from left to right\n")
from faster_whisper import WhisperModel; import lab
m = WhisperModel(f"{lab.DIR}/whisper", device="cpu", compute_type="int8", cpu_threads=2); long = np.concatenate([np.concatenate([speak(t)[0], np.zeros(rate // 3, np.float32)]) for t in LINES]); to16 = lambda a: np.interp(np.arange(int(len(a) * 16000 / rate)) * rate / 16000, np.arange(len(a)), a).astype(np.float32)
list(m.transcribe(to16(long[:rate]), language="en", beam_size=1)[0]); print("recording | calculating time | text")
for sec in (2, 5, 10, 30, 60): c = to16(long[:sec * rate]); t = time.perf_counter(); s = list(m.transcribe(c, language="en", beam_size=1)[0]); d = time.perf_counter() - t; print(f"{sec:7} s | {d:14.1f} s | {sum(len(x.text.split()) for x in s)} words")
s, info = m.transcribe(to16(speak(LINES[0])[0])); g = next(iter(s)); print(f"\nwhat the decoder writes first: language “{info.language}” ({info.language_probability:.0%} sure), then the task (write down or translate), then text with times: [{g.start:.1f}–{g.end:.1f}]{g.text}")
