# Purpose: who said what? A conversation of two or three voices is cut into short pieces; each piece gets a small “voice print” (timbre and pitch, calculated by hand), and pieces that sound alike are put together. How often is the right person beside the sentence? And with short interjections?
import numpy as np
from lab import speak
from voices import LINES
R = 24000
def print_of(a):          # voice print: average timbre (32 pitch bands) and pitch of the voice
    F = np.stack([a[i:i + 960] * np.hanning(960) for i in range(0, max(1, len(a) - 960), 480)]); F = F[(F ** 2).sum(1) > np.quantile((F ** 2).sum(1), .4)]; S = np.abs(np.fft.rfft(F, 2048)) ** 2; f = np.fft.rfftfreq(2048, 1 / R); e = np.geomspace(90, 8000, 33)
    M = np.stack([np.log(S[:, (f >= a) & (f < b + 12)].sum(1) + 1e-9) for a, b in zip(e, e[1:])], 1); M -= M.mean(1, keepdims=True); P = []
    for x in F[::3]: c = np.fft.irfft(np.abs(np.fft.rfft(x, 4096)) ** 2)[60:400]; P.append(R / (60 + c.argmax()))
    return np.r_[M.mean(0), np.median(P) / 25]
def group(V, k):          # k-means with several starts: k groups of similar voice prints
    best = None
    for s in range(20):
        r = np.random.default_rng(s); C = V[r.choice(len(V), k, replace=False)]
        for _ in range(30): g = ((V[:, None] - C[None]) ** 2).sum(-1).argmin(1); C = np.stack([V[g == i].mean(0) if (g == i).any() else C[i] for i in range(k)])
        e = ((V - C[g]) ** 2).sum()
        if best is None or e < best[0]: best = e, g
    return best[1]
def right(g, who): from itertools import permutations; k = max(max(g), max(who)) + 1; return max(np.mean([p[a] == b for a, b in zip(g, who)]) for p in permutations(range(k)))          # the names of the groups don't matter
def talk(voices, n=16, cut=None, seed=0): r = np.random.default_rng(seed); w = [int(x) for x in r.integers(0, len(voices), n)]; A = [speak(LINES[i % 20], voices[k])[0] for i, k in enumerate(w)]; A = [a[int(.15 * R):int((.15 + cut) * R)] if cut else a for a in A]; return A, w
if __name__ == "__main__":
    CASES = {"woman and man": ["af_heart", "am_michael"], "two women": ["af_heart", "bf_emma"], "two men": ["am_michael", "bm_george"], "three people": ["af_heart", "am_michael", "bf_emma"]}
    print("right person beside the sentence, 16 sentences\n" + f"{'':16} whole sentences | first 1.0 s | first 0.4 s (“yes”, “hm”)"); [print(f"{n:16} " + " | ".join(f"{right(group(np.stack([print_of(a) for a in A]), len(v)), w):{l}.0%}" for l, c in ((15, None), (11, 1.), (11, .4)) for A, w in [talk(v, cut=c)])) for n, v in CASES.items()]
    A, w = talk(CASES["three people"]); V = np.stack([print_of(a) for a in A]); print("\nhow many people are there? remaining spread by number of groups:"); [print(f"  {k}: {sum(((V[g == i] - V[g == i].mean(0)) ** 2).sum() for i in set(g)):.0f}") for k in (1, 2, 3, 4, 5) for g in [group(V, k)]]
    print("\ntelephone with two channels: customer left, agent right → no guessing needed, 100%")
