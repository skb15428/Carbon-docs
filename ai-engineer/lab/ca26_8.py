# Purpose: solution to the exercise: a watchman for a training run. Reads what the servers report (sign of life, own calculating time, loss), and says what's to be done: throw one out and take a spare, go back to the last good state, ring. And it never throws out so many that nothing's left.
import statistics as st
class Watchman:
    def __init__(s, servers, spare, silent=30., slow=1.10, rounds=20, most=3): s.on, s.spare, s.silent, s.slow, s.n, s.most = list(servers), list(spare), silent, slow, rounds, most; s.seen, s.T, s.loss, s.good, s.out, s.log = {x: 0. for x in servers}, {x: [] for x in servers}, [], 0, [], []
    def report(s, server, now, own): s.seen[server] = now; s.T.setdefault(server, []).append(own); del s.T[server][:-s.n]
    def round(s, k, loss, now):          # after every round → list of (what, …)
        do = []; dead = [x for x in s.on if now - s.seen.get(x, now) > s.silent]; M = {x: st.median(s.T[x]) for x in s.on if len(s.T.get(x, [])) >= s.n}; mid = st.median(M.values()) if M else None; lame = [x for x, m in M.items() if m > s.slow * mid and x not in dead]
        if len(dead) > s.most: return [("ring", f"{len(dead)} servers silent at once: that's the network or the hall, not the servers")]          # don't throw anybody out
        for x, why in [(x, "silent") for x in dead] + [(x, "slow") for x in lame[:1]]:
            if not s.spare: do.append(("ring", f"{x} is {why}, no spare left")); continue
            y = s.spare.pop(0); s.on[s.on.index(x)] = y; s.out.append(x); s.seen[y] = now; do.append(("replace", x, y, why))
        L = [l for _, l in s.loss[-30:]]
        if loss != loss or (len(L) >= 10 and loss > st.median(L) + 8 * max(1e-3, st.pstdev(L))): do.append(("back to", s.good, "loss jumps")); s.loss = [(a, l) for a, l in s.loss if a <= s.good]
        else:
            s.loss.append((k, loss))
            if k % 10 == 0 and len(s.loss) > 5: s.good = k - 5          # a state only counts as good five rounds later
        dead and not any(d[0] == "back to" for d in do) and do.append(("back to", s.good, "server lost")); s.log += do; return do
if __name__ == "__main__":
    import random
    r = random.Random(0); S = [f"s{i}" for i in range(64)]; w = Watchman(S, ["r1", "r2", "r3"]); L = lambda k: 3 - k * .005 + r.gauss(0, .01); t = 0.
    for k in range(1, 121):
        t += 3
        for x in w.on: (x == "s9" and k > 40) or w.report(x, t, r.gauss(1, .01) * (1.2 if x == "s20" and k > 60 else 1))
        a = w.round(k, float("nan") if k == 100 else L(k), t); a and print(f"round {k:3}: {a}")
    assert w.out == ["s9", "s20"] and "s9" not in w.on and len(w.on) == 64; assert [d[0] for d in w.log] == ["replace", "back to", "replace", "back to"] and w.log[-1][1] < 100
    v = Watchman(S, ["r1"]); [v.report(x, 0., 1.) for x in S]; [v.report(x, 100., 1.) for x in S[:50]]; a = v.round(1, 3., 100.); assert a[0][0] == "ring" and len(v.on) == 64 and v.spare == ["r1"]; print("14 silent at once →", a[0][1]); print("everything right")
