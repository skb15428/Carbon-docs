# Purpose: has the customer finished, or is he only thinking? 16 sentences with pauses in the middle ("my number is … er … 98200 …"). A fixed waiting time cuts people off or makes them wait; reading the text as well helps. Measured on real sound.
import re, numpy as np
from lab import speak
from voices import text
R = 24000
T = [("My phone number is", "nine eight two zero zero"), ("I would like to cancel order", "one zero six zero"), ("The mixer is broken and", "I want my money back."), ("Can you send it to", "my brother in Nashik?"), ("I ordered it on", "the third of March."), ("Yes, but", "only if it is free."), ("My name is", "Ravi Menon."), ("It makes a noise when", "I switch it on.")]
WHOLE = ["Where is my parcel?", "I want to speak to a person.", "Yes, please.", "Please cancel the order.", "The jar is broken.", "How much does it cost?", "No, thank you.", "My order number is one zero six zero."]
def turn(a, b, pause, seed): r = np.random.default_rng(seed); x = np.concatenate([a, np.zeros(int(pause * R), np.float32), b]) if b is not None else a; return (x + r.normal(0, .002, len(x))).astype(np.float32)
def silences(x, frame=.02, loud=.012):          # stretches of silence: (start, length) in seconds, by loudness in 20-ms pieces
    n = int(frame * R); e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)]) > loud; out = []; s = None
    for i, on in enumerate(e):
        if on: (out.append((s * frame, (i - s) * frame)) if s is not None and e[:s].any() else None); s = None
        elif s is None: s = i
    return out
def finished(t):          # does the text sound finished? words after which something has to follow; numbers that are too short
    t = t.lower().strip(" .…"); w = re.findall(r"[a-z']+|\d+", t); return bool(w) and w[-1] not in "is to and but on when the a my for with or because order at in of if number".split() and not re.search(r"\bnumber is\b", t) or bool(re.search(r"\d{4,}|(\d\D*){4,}$", t))
if __name__ == "__main__":
    r = np.random.default_rng(1); cut = [(turn(speak(a)[0][:-int(.25 * R)], speak(b)[0], p, i), a) for i, (a, b) in enumerate(T) for p in (r.uniform(.4, 1.5),)]; whole = [turn(speak(t)[0], None, 0, 50 + i) for i, t in enumerate(WHOLE)]; longest = [max([l for _, l in silences(x)] or [0]) for x, _ in cut]; inner = [max([l for _, l in silences(x)] or [0]) for x in whole]
    print(f"pauses for thinking in 8 sentences: {', '.join(f'{l:.1f}' for l in sorted(longest))} s; longest pause inside 8 fluent ones: {max(inner):.1f} s\n\nrule                                       | cut off, of 8 | waits after the last word")
    for w in (.3, .5, .8, 1.2, 1.6): print(f"silence of {w} s                           | {sum(l > w for l in longest):13} | {w:.1f} s")
    F = [finished(text(x[:int((next(s for s, l in silences(x) if l == m) + .3) * R)])) for (x, _), m in zip(cut, longest)]; G = [finished(text(x)) for x in whole]; print(f"0.3 s if the text sounds finished, else 1.6 | {sum(f and l > .3 or l > 1.6 for f, l in zip(F, longest)):12} | {np.mean([.3 if g else 1.6 for g in G]):.1f} s on average\n\n“finished?” by the text: {sum(not f for f in F)} of 8 half sentences recognised as unfinished, {sum(G)} of 8 whole ones as finished")
    print("not noticed:", [a for (x, a), f in zip(cut, F) if f] + [t for t, g in zip(WHOLE, G) if not g])
