# Purpose: writing along while people are talking, or afterwards in peace? The same meeting (first 26 sentences, four synthetic voices, some room noise) recognised twice: in pieces of four seconds as they arrive, and whole afterwards. Words wrong, and: are names, numbers and days right?
import numpy as np
from lab import hear, speak
from meeting import VOICE, meeting
from voices import words
R = 24000
def sound(n=26, noise=.004, seed=0):
    T, *_ = meeting(seed); r = np.random.default_rng(0); A = [np.r_[speak(t, VOICE[w])[0], np.zeros(int(.25 * R))] for w, t, _ in T[:n]]; a = np.concatenate(A); return a + r.normal(0, noise, len(a)).astype(np.float32), T[:n], np.cumsum([0] + [len(x) for x in A]) / R
def errors(a, b):          # word error rate
    a, b = words(a), words(b); D = np.arange(len(b) + 1)
    for i, x in enumerate(a, 1):
        P, D = D, np.r_[i, np.zeros(len(b), int)]
        for j, y in enumerate(b, 1): D[j] = min(P[j] + 1, D[j - 1] + 1, P[j - 1] + (x != y))
    return D[-1] / len(a)
if __name__ == "__main__":
    a, T, _ = sound(); truth = " ".join(t for _, t, _ in T); W = {}
    W["in pieces of 4 s, as it comes"] = " ".join(s[2] for i in range(0, len(a), 4 * R) for s in hear(a[i:i + 4 * R]))
    W["in pieces of 12 s"] = " ".join(s[2] for i in range(0, len(a), 12 * R) for s in hear(a[i:i + 12 * R])); W["whole, afterwards"] = " ".join(s[2] for s in hear(a)); names = "Asha, Ravi, Meera, Imran, Lotus Lights, Sunrise Glass, Bright and Sons, Nashik, Diwali"; W["whole, with a list of names"] = " ".join(s[2] for s in hear(a, prompt=f"Meeting at Kaveri Home. Names: {names}."))
    key = [w for w in ("lotus", "sunrise", "bright", "nashik", "diwali", "ravi", "meera", "imran", "ninth", "second", "fifteenth", "friday", "monday", "wednesday", "thursday", "tuesday", "lakh", "30", "45", "60", "green", "orange", "brown") if w in truth.lower()]; print(f"{len(a) / R:.0f} seconds, {len(words(truth))} words\n\nway                             | words wrong | important words right | written after")
    for (n, t), d in zip(W.items(), ("4–5 s", "12–14 s", "the end", "the end")): print(f"{n:31} | {errors(truth, t):11.1%} | {sum(min(truth.lower().count(k), t.lower().count(k)) for k in key):10} of {sum(truth.lower().count(k) for k in key)} | {d}")
