# Purpose: three copies of every shard, so that one may break down. Asha saves a note and looks for it at once: not there! She's been sent to a copy that's half a second behind. How often does that happen, and what does it cost to rule it out?
import random
def lag(r): return r.lognormvariate(-2.3, 1.0) + (4. if r.random() < .004 else 0.)          # seconds until a copy has it: middle 0.1, sometimes a hiccup
def look(way, wait, n=60_000, seed=0, down=.002):          # wait: seconds between saving and looking
    r = random.Random(seed); old = fail = 0; T = []
    for _ in range(n):
        L = sorted([0., lag(r), lag(r)]); up = [r.random() > down for _ in range(3)]; a = wait; ms = lambda: 6 * r.lognormvariate(0, .3)
        if way == "any copy": k = r.randrange(3); fresh = L[k] <= a if up[k] else L[(k + 1) % 3] <= a; T.append(ms())
        elif way == "always the leader":
            fresh = True
            if not up[0]: fail += 1; continue
            T.append(ms() + 1.5)
        elif way == "two of three (majority)": T.append(sorted(ms() for _ in range(3))[1]); fresh = True; fail += sum(up) < 2
        else:          # “I need at least version 81”: take any copy that's got that far, otherwise wait a moment or go to the leader
            k = r.randrange(3); behind = L[k] - a; T.append(ms() + (0 if behind <= 0 else min(behind * 1000, 20) + (ms() if behind > .02 else 0))); fresh = True
        old += not fresh
    T.sort(); return old / n, fail / n, T[len(T) // 2], T[int(.99 * len(T))]
if __name__ == "__main__":
    print("3 copies; looked for 0.2 s after saving\n\nread from                 | doesn't find his own | no answer | middle | 99% under"); [print(f"{w:26}| {o:20.1%} | {f:9.2%} | {m:4.1f} ms | {p:4.1f} ms") for w in ("any copy", "always the leader", "two of three (majority)", "any that's at version 81") for o, f, m, p in [look(w, .2)]]
    print("\nfrom any copy, looked for after …: " + ", ".join(f"{w} s {look('any copy', w)[0]:.1%}" for w in (0, .05, .2, 1, 5))); r = random.Random(1); print(f"a leader falls over with the last 0.1 s not passed on yet: written to 1 copy {sum(min(lag(r), lag(r)) > .1 for _ in range(20000)) / 20000:.0%} of these lost; written to 2 of 3 before saying “saved”: 0%")
