# Purpose: writing down while somebody is still speaking. The recording arrives in pieces; how many words are wrong if each piece is recognised alone, and how long do you wait? Then the trick: always recognise the last seconds again and only show what comes out the same twice.
import numpy as np
from lab import speak
from voices import LINES, text, wer, words
R = 24000; gap = np.zeros(int(.4 * R), np.float32); GROUPS = [LINES[i:i + 4] for i in range(0, 20, 4)]; AUDIO = [np.concatenate([np.concatenate([speak(t)[0], gap]) for t in g]) for g in GROUPS]
def pieces(a, sec, overlap=0.): n = int(sec * R); return " ".join(text(a[max(0, i - int(overlap * R)):i + n]) for i in range(0, len(a), n))
def agree(a, step=1., window=12.):          # every second: recognise the last 12 seconds again, fix the words that were the same twice in a row
    done, last, start, delay = [], [], 0., []
    for t in np.arange(step, len(a) / R + step, step):
        from lab import hear
        w = [(s, e, x) for s, e, x in hear(a[int(start * R):int(t * R)], R, words=True)]; same = 0
        while same < min(len(w), len(last)) and words(w[same][2]) == words(last[same][2]): same += 1
        fix = w[:same] if t < len(a) / R else w
        if fix: done += [x for *_, x in fix]; delay += [t - (start + e) for _, e, _ in fix]; start += fix[-1][1]; w = [(s - fix[-1][1], e - fix[-1][1], x) for s, e, x in w[same:]]
        last = w
        if t - start > window: start = t - window / 2; last = []
    return " ".join(done), float(np.mean(delay))
if __name__ == "__main__":
    whole = [text(a) for a in AUDIO]; print(f"{len(AUDIO)} recordings of about {np.mean([len(a) / R for a in AUDIO]):.0f} seconds\n{'':46} words wrong | a word appears after … on average"); ref = [" ".join(g) for g in GROUPS]
    print(f"{'whole recording at the end':46} {wer(zip(ref, whole)):11.0%} | {np.mean([len(a) / R / 2 for a in AUDIO]):.1f} s"); [print(f"{f'pieces of {s} s, each on its own':46} {wer(zip(ref, [pieces(a, s) for a in AUDIO])):11.0%} | {s / 2:.1f} s") for s in (1, 2, 5)]
    A = [agree(a) for a in AUDIO]; print(f"{'every second, shown when the same twice':46} {wer(zip(ref, [t for t, _ in A])):11.0%} | {np.mean([d for _, d in A]):.1f} s\n\ncut in the middle of a word (pieces of 1 s): “{pieces(AUDIO[0], 1)[:150]}”")
