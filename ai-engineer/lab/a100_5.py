# Purpose: how does the sound travel? Packets of 20 ms over a poor mobile network. Once like a web page (TCP: nothing may be missing, everything behind waits), once like a telephone call (WebRTC over UDP: what's late is skipped). What does the ear get, and what does the speech recognition still understand?
import numpy as np
from lab import speak
from voices import LINES, text, wer
r = np.random.default_rng(0); R = 24000; F = int(.02 * R)
def arrive(n, loss, base=60, jitter=15, burst=.5):          # arrival time of n packets in ms; lost ones come in groups
    lost = np.zeros(n, bool); bad = False
    for i in range(n): bad = r.random() < (burst if bad else loss * (1 - burst) / (1 - loss + 1e-9)); lost[i] = bad
    return np.arange(n) * 20 + base + r.gamma(2, jitter / 2, n), lost
def tcp(n, loss): t, lost = arrive(n, loss); t = t + lost * (2 * 60 + 100); return np.maximum.accumulate(t), np.zeros(n, bool)          # asked for again, and everything behind it waits
def udp(n, loss): return arrive(n, loss)
def play(t, lost, buffer): due = 60 + buffer + np.arange(len(t)) * 20; return (t > due) | lost          # which packets are missing at the moment they should sound?
def patch(a, miss): x = a.copy(); [x.__setitem__(slice(i * F, (i + 1) * F), x[max(0, (i - 1) * F):i * F] * .6 if i and len(x[(i - 1) * F:i * F]) == len(x[i * F:(i + 1) * F]) else 0) for i in np.flatnonzero(miss)]; return x          # gap: repeat the last piece more quietly
if __name__ == "__main__":
    print("20-ms packets, 60 ms on the way ± 15; missing at the moment of playing\nlost | buffer | like a web page (TCP) | like a call (WebRTC)")
    for loss in (.0, .02, .05, .10):
        for b in ((60,) if loss != .05 else (20, 60, 200)): print(f"{loss:4.0%} | {b:3} ms | {np.mean([play(*tcp(1500, loss), b).mean() for _ in range(20)]):21.0%} | {np.mean([play(*udp(1500, loss), b).mean() for _ in range(20)]):.0%}")
    L = LINES; A = [speak(t)[0] for t in L]; print("\nspeech recognition on what arrives (20 sentences), words wrong:"); [print(f"  {loss:3.0%} of the packets lost, gaps smoothed over: {wer([(t, text(patch(a, play(*udp(len(a) // F, loss), 60)))) for t, a in zip(L, A)]):.0%}") for loss in (0, .05, .10, .20, .40)]
