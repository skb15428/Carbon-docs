# Purpose: the exercise: a report for speech recognition. Not only the word error rate, but by group (voice, noise), with the words that matter counted separately, with an interval, and with the sentences where the meaning flips.
import re, numpy as np
from voices import align, words
NOT = {"not", "no", "never", "without"}
def report(rows, key=lambda w: any(c.isdigit() for c in w), rng=np.random.default_rng(0)):
    """rows: (group, said, heard); key: which words matter most"""
    E = []
    for g, r, h in rows: a, b = words(r), words(h); k = [w for w in a if key(w)]; E.append((g, sum(align(a, b)), len(a), sum(k.count(w) > b.count(w) for w in set(k)), len(set(k)), len(NOT & set(a)) != len(NOT & set(b)), r, h))
    rate = lambda S: sum(e[1] for e in S) / max(1, sum(e[2] for e in S)); boot = [rate([E[i] for i in rng.integers(0, len(E), len(E))]) for _ in range(2000)]
    print(f"all: {rate(E):.1%} words wrong (95%: {np.quantile(boot, .025):.1%} – {np.quantile(boot, .975):.1%}), {len(E)} sentences"); out = {}
    for g in dict.fromkeys(e[0] for e in E): S = [e for e in E if e[0] == g]; out[g] = rate(S); print(f"  {g:14} {rate(S):5.1%} | important words lost {sum(e[3] for e in S)} of {sum(e[4] for e in S)}" + ("  ← more than twice the average of the others" if len({e[0] for e in E}) > 1 and rate(S) > 2 * rate([e for e in E if e[0] != g]) + .01 else ""))
    flip = [e for e in E if e[5]]; [print(f"  MEANING REVERSED: “{e[6]}” → “{e[7]}”") for e in flip]; return dict(wer=rate(E), groups=out, flips=len(flip))
if __name__ == "__main__":
    R = [("quiet", "Cancel order 1060, please.", "cancel order 1060 please"), ("quiet", "I paid 499 rupees.", "I paid 499 rupees."), ("quiet", "Where is my parcel?", "where is my parcel"), ("quiet", "The jar is broken.", "the jar is broken"),
         ("street", "Do not cancel my order.", "do cancel my order"), ("street", "My number is 98200.", "my number is 98100"), ("street", "Where is the courier now?", "where is the current now"), ("street", "Can I pay by card?", "can I pay by card")]
    r = report(R); assert r["groups"]["quiet"] == 0 and r["groups"]["street"] > .1 and r["flips"] == 1; assert report([("a", "one two three", "one two three")])["wer"] == 0
