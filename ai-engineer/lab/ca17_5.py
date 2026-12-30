# Purpose: eight teams, eight cards. Each team its own, or all in one pot? Teams have their rush at different times. Then the largest pot: which card should a question go to, and what happens when one of the eight drops out in the middle?
import numpy as np
from fleet import fleet
from gpusim import GPU, Req, report
from ca17_1 import CARD
def teams(sec=240, seed=4, n=8):          # each team normally 9 questions a second, and once 40 seconds of rush with 30; 60% of the questions begin with the team's own 2,500 words of instructions
    r = np.random.default_rng(seed); L = []
    for k in range(n):
        s = r.uniform(20, sec - 60); T = [t for t in np.cumsum(r.exponential(1 / 30, 30 * sec)) if t < sec and r.random() < (1 if s < t < s + 40 else .3)]
        for t in T: own = r.random() < .6; q = Req(t, int(min(6000, r.lognormal(np.log(600), .7))) + (2500 if own else 0), min(1200, max(5, r.lognormal(np.log(180), .7))), tag=k); q.cached = 0; L.append((q, own))
    return L
def play(rule, die=None, spare=0, seed=4):
    L = teams(seed=seed); own = {id(q): o for q, o in L}; has = {}; i = [0]
    def choose(S, r, t):
        if rule == "own": s = S[r.tag] if len(S) == 8 else S[r.tag % len(S)]
        elif rule == "turn": i[0] += 1; s = S[i[0] % len(S)]
        elif rule == "least": s = min(S, key=lambda s: s.work_left())
        else: s = min(S, key=lambda s: s.work_left() + (0 if not own[id(r)] or r.tag in has.get(s.name, ()) else 2500 * 3))          # whoever already knows the instructions has an advantage worth three times reading them
        if own[id(r)]:
            K = has.setdefault(s.name, [])
            if r.tag in K: r.cached = 2500; r.left = r.inp - 2500; K.remove(r.tag)
            K.append(r.tag); del K[:-4]          # every card keeps the beginnings of four teams
        return s
    def dies(F):          # one card drops out: whoever was on it starts again elsewhere, from the beginning
        d = F[2]; d.ready = False; lost = [r for r in d.W + d.A if r.end is None]; d.W, d.A = [], []
        for r in lost: r.left, r.done, r.first, r.last, r.gaps, r.kicked = r.inp, 0, None, None, [], r.kicked + 1; min([s for s in F if s.ready], key=lambda s: s.work_left()).add(r)
    fleet([q for q, _ in L], 8 + spare, choose, events=[(die, dies)] if die else None, gpu=GPU(**CARD), chunk=1024); R = [q for q, _ in L]; o = report(R); return o["ok"] * o["n"] / o["all"], o["ttft95"], sum(r.cached for r in R) / sum(2500 for r in R if own[id(r)]), sum(r.kicked > 0 for r in R)
if __name__ == "__main__":
    print("8 teams, 8 cards, every team has 40 seconds of rush at some time\n\nway                                        | served in time | first word, 95% | instructions already there")
    for n, k in (("each team its own card", "own"), ("one pot, in turn", "turn"), ("one pot, whoever has least to do", "least"), ("+ prefers whoever knows the instructions", "knows")): o, f, c, _ = play(k); print(f"{n:43}| {o:13.0%}  | {f:13.2f} s | {c:.0%}")
    print("\none card drops out after 100 s:"); [print(f"   {n:28} served in time {o:4.0%}, first word 95% {f:6.2f} s, started again: {l} people") for n, sp in (("7 cards left", 0), ("one more from the start (9)", 1)) for o, f, _, l in [play("knows", die=100, spare=sp)]]
