# Purpose: finding the place in a recording. A spoken guide (made here with a synthetic voice) is written down with times, cut into pieces of about 15 seconds, and searched. How near does the hit land to the right second? And which words does the machine mishear?
import numpy as np
from lab import embed, hear, speak
PARTS = ["Welcome to Kaveri Home. My name is Asha, and today we look after the water purifier WP-9.", "First, close the tap on the wall and pull the plug. Safety always comes first.", "The filter set has the number P-9001. You can order it on our website for twelve hundred and fifty rupees.", "Turn the white cap to the left until it clicks, and lift the old filter out. A little water may drip, so put a cloth underneath.", "Push the new filter in with the arrow pointing upwards. The arrow is important. If it points down, the pump will run dry.",
         "Now open the tap slowly and wait until the tank is full. Throw away the first two tanks, because they contain carbon dust.", "To delete the error message E6, hold the button on the front for five seconds. The light turns green.", "Every three months you should clean the tank. Use the cleaning programme, never bleach.", "If water runs out at the bottom, close the tap at once and call our service on zero two zero, five five five zero, one one eight.", "That was it. If something is unclear, write to us. Thank you for watching, and see you soon."]
audio, starts, t = [], [], 0.
for p in PARTS: a, rate = speak(p); starts.append(t); audio += [a, np.zeros(int(.5 * rate), np.float32)]; t += len(a) / rate + .5
sound = np.concatenate(audio); S = hear(sound, rate); print(f"{t:.0f} seconds, {len(S)} lines written down\n"); pieces = []
for a, b, w in S:                                                             # join lines until about 15 seconds are full
    if pieces and b - pieces[-1][0] < 15: pieces[-1] = (pieces[-1][0], b, pieces[-1][2] + " " + w)
    else: pieces.append((a, b, w))
V = embed([p[2] for p in pieces], "minilm"); L = embed([w for _, _, w in S], "minilm")
ASK = [("How do I get rid of E6?", 6), ("Which direction does the arrow have to point?", 4), ("What do I do if it leaks?", 8), ("How much is a new filter?", 2), ("Why throw away the first water?", 5), ("May I use bleach?", 7), ("How do I take out the old filter?", 3), ("What should I do before I start?", 1)]; off = []
print("question                                        right place   found   off by")
for q, k in ASK: e = embed([q], "minilm", "query")[0]; i = int(np.argmax(V @ e)); a, b, _ = pieces[i]; inside = [j for j, (x, y, _) in enumerate(S) if a <= x < b]; j = max(inside, key=lambda j: L[j] @ e); s = S[j][0]; off.append(abs(s - starts[k])); print(f"{q:46} {starts[k]:6.0f} s   {s:5.0f} s   {s - starts[k]:+4.0f} s")
print(f"\nwithin 10 seconds: {sum(o <= 10 for o in off)} of {len(ASK)}"); full = " ".join(w for *_, w in S)
for word in ("Kaveri", "Asha", "WP-9", "P-9001", "E6", "1250", "020 5550 118"): print(f"  {word:14} {'written down like that' if word.lower() in full.lower() else 'NOT found by searching for the word'}")
print("  heard:", S[0][2], "|", next(w for *_, w in S if "order" in w or "number" in w))
