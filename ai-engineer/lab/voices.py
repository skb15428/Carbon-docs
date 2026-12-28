# voices.py: spoken sentences for practising: 20 sentences of the shop with what's really said, made with a synthetic voice; noise, telephone, and the word error rate. Used by the pages 99 and 100.
import re, numpy as np
from lab import hear, speak
LINES = ["Hello, I would like to cancel my order one zero six zero.", "Where is my parcel? It should have arrived on Tuesday.", "The mixer makes a loud noise and smells of burning.", "I paid with my credit card, but the money has not come back yet.", "Can you deliver to Ladakh before the fifteenth of March?", "My phone number is nine eight two zero zero, four four four four four.", "The glass jar was broken when I opened the box.", "How much does the induction cooktop cost with the discount?", "I am not happy with the answer that your colleague gave me.", "Please send the invoice to the office in Nashik.",
         "Does the warranty also cover the motor of the hand blender?", "I ordered two kettles, but only one was in the parcel.", "Can I change the delivery address to my brother's house?", "The water purifier shows the error E six.", "I would like to speak to a person, please.", "Is the rice cooker available in the shop in Pune?", "Thank you, that was all I wanted to know.", "Which points do I get with the silver membership?", "The courier rang the bell and left after ten seconds.", "Do not cancel the order, I only want to change the address."]
SMALL = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten".split())}
def words(t, tidy=True):          # tidy: small letters, no punctuation, number words as digits, digits one by one
    if not tidy: return t.split()
    t = t.lower().replace("'s", "s").replace("don't", "do not").replace("i'd", "i would").replace("i'm", "i am").replace("fifteenth", "15th"); t = re.sub(r"[^\w\s]", " ", t); out = []
    for w in t.split(): w = SMALL.get(w, w); out += list(w) if w.isdigit() and len(w) > 2 else re.findall(r"[a-z]+|\d+(?:th)?", w)
    return out
def align(ref, hyp):          # edit distance: (replaced, left out, added)
    n, m = len(ref), len(hyp); D = [[(i + j, 0, i, j) if i == 0 or j == 0 else None for j in range(m + 1)] for i in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            a, b, c = D[i - 1][j - 1], D[i - 1][j], D[i][j - 1]; k = ref[i - 1] != hyp[j - 1]
            D[i][j] = min((a[0] + k, a[1] + k, a[2], a[3]), (b[0] + 1, b[1], b[2] + 1, b[3]), (c[0] + 1, c[1], c[2], c[3] + 1))
    return D[n][m][1:]
def wer(pairs, tidy=True): e = n = 0; [((e := e + sum(align(words(r, tidy), words(h, tidy)))), (n := n + len(words(r, tidy)))) for r, h in pairs]; return e / n          # word error rate = (replaced + left out + added) ÷ words really spoken
def text(audio, rate=24000, **kw): return " ".join(t for *_, t in hear(audio, rate, **kw))
def noise(audio, db, seed=0): r = np.random.default_rng(seed); n = np.cumsum(r.normal(size=len(audio))); n -= np.convolve(n, np.ones(400) / 400, "same"); n = n / n.std() + r.normal(size=len(audio)); return (audio + n / n.std() * audio.std() / 10 ** (db / 20)).astype(np.float32)          # hum and hiss, db: how much louder the voice is
def phone(audio, rate=24000):          # telephone: only 300 to 3,400 Hz, 8,000 values a second, coarse steps (µ-law)
    f = np.fft.rfft(audio); q = np.fft.rfftfreq(len(audio), 1 / rate); f[(q < 300) | (q > 3400)] = 0; x = np.fft.irfft(f, len(audio))[::rate // 8000]; x = x / (np.abs(x).max() + 1e-9); y = np.round(np.sign(x) * np.log1p(255 * np.abs(x)) / np.log(256) * 127) / 127; return (np.sign(y) * (256 ** np.abs(y) - 1) / 255 * .5).astype(np.float32), 8000
