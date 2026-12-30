# Purpose: by which number does the operator see that a card's getting full? The same card at seven levels of load, and six numbers from its display board. A good number rises early, evenly, and says how many cards are missing.
import numpy as np
from fleet import Server
from gpusim import GPU, report, work
from ca17_1 import CARD
def board(rate, sec=60, seed=6):
    s = Server("a", GPU(**CARD), chunk=1024); R = work(rate, sec, seed=seed); busy, S, t = 0., [], 0.
    for r in R:
        while t + .25 <= r.t: b = s.t; s.run(t); t += .25; S.append((bool(s.A), len(s.A), len(s.W), sum(x.inp - x.left + x.done for x in s.A) / s.cap, sum(x.left for x in s.W + s.A)))
        s.run(r.t); s.add(r)
    s.run(sec + 90); o = report(R); M = np.array(S[len(S) // 3:], float).mean(0); return dict(util=M[0], inside=M[1], waiting=M[2], kv=M[3], unread=M[4], ttft95=o["ttft95"], ok=o["ok"] * o["n"] / o["all"])
if __name__ == "__main__":
    print("people/s | GPU utilisation | people inside | waiting | memory for notes | unread tokens | first word, 95% | served in time"); D = {}
    for x in (2, 5, 10, 15, 18, 21, 25, 30): d = D[x] = board(x); print(f"{x:8} | {d['util']:15.0%} | {d['inside']:13.0f} | {d['waiting']:7.0f} | {d['kv']:16.0%} | {d['unread']:13,.0f} | {d['ttft95']:13.2f} s | {d['ok']:.0%}")
    goal = D[15]["inside"]; print(f"\nrule: {goal:.0f} people inside per card (that's 15 a second, with room for a jump)\ncards = people inside in all ÷ {goal:.0f}, for instance 300 → {int(np.ceil(300 / goal))} cards")
