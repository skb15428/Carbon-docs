# Purpose: the customer interrupts. Two problems, measured on real sound: the microphone also hears the agent itself (echo), and a friendly “hm-hm” isn't an interruption. And: what has the customer really heard when the agent stops?
import numpy as np
from lab import hear, speak
R = 24000; r = np.random.default_rng(0)
AGENT = speak("Your order was delivered on the fifth of May. You can send it back within forty five days, free of charge, if you use the original box.")[0]
STOP = [speak(t, v)[0] for t, v in (("Wait, stop, that is wrong.", "bm_george"), ("No, I meant the other order.", "am_michael"), ("Hold on, please.", "af_bella"), ("But I never got it!", "bf_emma"))]; HM = [speak(t, v)[0][:int(.55 * R)] for t, v in (("Yes.", "bm_george"), ("Okay.", "am_michael"), ("Hm.", "af_bella"), ("Right.", "bf_emma"))]
def room(a, loud=.45): e = np.zeros(int(.05 * R)); e[[240, 700, 1100]] = loud, -loud * .4, loud * .25; return np.convolve(a, e)[:len(a)]          # loudspeaker → microphone, with two reflections
def mic(speech, at, loud=.45): m = room(AGENT, loud).astype(np.float32); i = int(at * R); n = min(len(speech), len(m) - i); m[i:i + n] += speech[:n]; return m + r.normal(0, .002, len(m)).astype(np.float32)
def cancel(m, ref, learn=2.):          # echo cancelling: the agent's own voice is known. In the first 2 seconds, while only the agent speaks, find out how it arrives in the microphone; then subtract it
    n = int(learn * R); X, Y = np.fft.rfft(ref[:n], 2 * n), np.fft.rfft(m[:n], 2 * n); h = np.fft.irfft(np.conj(X) * Y / (np.abs(X) ** 2 + 1e-2 * np.mean(np.abs(X) ** 2)))[:1200]; return np.r_[np.zeros(n), (m - np.convolve(ref, h)[:len(m)])[n:]]          # h: the room as 1,200 numbers
def loud_from(x, level=.03, need=.2, frame=.02):          # first moment at which it has been loud for most of `need` seconds (70%)
    n = int(frame * R); e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)]) > level; k = int(need / frame); return next(((i + k) * frame for i in range(len(e) - k) if e[i:i + k].mean() >= .7), None)
if __name__ == "__main__":
    at = 3.0; print(f"the agent speaks for {len(AGENT) / R:.1f} s, the customer cuts in after {at:.0f} s\n{'':50} real ones noticed | stops for “hm-hm” | stops for itself")
    for name, clean, need in (("loud = interruption", False, .2), ("echo removed first", True, .2), ("echo removed, at least 0.7 s of speech", True, .7)):
        f = (lambda m: cancel(m, AGENT)) if clean else (lambda m: m); S = [loud_from(f(mic(s, at)), need=need) for s in STOP]; H = [loud_from(f(mic(s, at)), need=need) for s in HM]; N = [loud_from(f(mic(np.zeros(10, np.float32), at, l)), need=need) for l in (.3, .45, .6, .8)]
        good = [t for t in S if t and at <= t <= at + 1.5]; print(f"{name:50} {len(good):9} of 4     | {sum(bool(t) for t in H):8} of 4     | {sum(bool(t) for t in N):8} of 4" + (f"   (after {np.mean(good) - at:.1f} s)" if good else ""))
    w = hear(AGENT, R, words=True); stop = at + .6; said = " ".join(x for s, e, x in w); got = " ".join(x for s, e, x in w if e <= stop); print(f"\nwritten by the model: {said}\nreally heard:         {got} …\n→ only the second line belongs in the history, otherwise the model believes it has mentioned the box")
