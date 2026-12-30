# Purpose: who said it? One microphone in the middle of the table, voices told apart by their sound; or each person has a track of her own, as in a video call. What does a wrong name do to the tasks? Really measured with four synthetic voices in a room with echo, where people also talk at the same time.
import numpy as np
from a99_5 import group, print_of, right
from ca13_1 import sound
from lab import speak
from meeting import VOICE, WHO, meeting
from itertools import permutations
def name(g, who, V, known=None):          # numbers of the groups → names. known: a voice sample of everybody from earlier meetings
    if known is None: best = max(permutations(range(4)), key=lambda p: np.mean([p[a] == b for a, b in zip(g, who)])); return [best[a] for a in g]
    return [int(((known - v) ** 2).sum(1).argmin()) for v in V]
def room(A, r, echo=.35, over=.45):          # one microphone in the middle: echo from the walls, noise, and in every second or third sentence somebody else talks at the same time
    h = np.exp(-np.arange(int(.35 * 24000)) / (.09 * 24000)) * r.normal(0, 1, int(.35 * 24000)); h /= np.sqrt((h ** 2).sum()); out = []
    for i, a in enumerate(A):
        x = a.copy(); b = A[int(r.integers(len(A)))]
        if r.random() < over: n = min(len(x), len(b)); x[:n] = x[:n] + b[:n] * r.uniform(.4, 1.)
        x = x + echo * 2 * np.convolve(x, h)[:len(x)]; out.append(x + r.normal(0, .004, len(x)))
    return out
if __name__ == "__main__":
    T, _, todo = meeting(0); S = [(w, t, m) for w, t, m in T]; r = np.random.default_rng(1); A = room([speak(t, VOICE[w])[0] for w, t, _ in S], r); who = [WHO.index(w) for w, *_ in S]; V = np.stack([print_of(a) for a in A]); sec = np.array([len(a) / 24000 for a in A])
    K = np.stack([np.mean([print_of(speak(t, VOICE[w])[0]) for t in ("Good morning, this is my voice for the minutes.", "The meeting starts at ten and lasts one hour.")], 0) for w in WHO]); G = name(group(V, 4), who, V); H = name(None, who, V, K)
    own = [i for i, (_, _, m) in enumerate(S) if m in ("promise", "yes")]; print(f"{len(S)} sentences, {sum(sec < 2)} of them shorter than 2 s\n\nway                                     | right person | short ones | owner of the {len(own)} promises right")
    for n, g in (("one microphone, sorted by sound", G), ("+ voice samples of the four", H), ("a track of her own per person", who)): ok = np.array(g) == np.array(who); print(f"{n:39} | {ok.mean():12.0%} | {ok[sec < 2].mean():10.0%} | {ok[own].sum()} of {len(own)}")
    i = next((i for i in own if G[i] != who[i]), own[0]); print(f"\nexample: “{S[i][1]}” said {S[i][0]}, sorted by sound: {WHO[G[i]]}, with samples: {WHO[H[i]]}")
