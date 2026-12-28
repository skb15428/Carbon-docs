# Purpose: a limit for tokens as an exercise: requests and tokens per minute, set aside an estimate, settle up at the end, give back what a crashed worker left behind, and tell the customer when it's worth trying again.
class Limiter:
    def __init__(s, rpm, tpm, burst=.25, lease=120.): s.rate = dict(req=rpm / 60, tok=tpm / 60); s.top = dict(req=max(1, rpm * burst), tok=tpm * burst); s.level = dict(s.top); s.t, s.lease, s.held = 0., lease, {}
    def fill(s, now):
        for k in s.level: s.level[k] = min(s.top[k], s.level[k] + (now - s.t) * s.rate[k])
        s.t = now
        for i, (put, until) in list(s.held.items()):
            if until <= now: del s.held[i]; s.level["tok"] = min(s.top["tok"], s.level["tok"] + put)          # nobody has reported back: release it
    def start(s, id_, inp, guess, now):          # → (allowed, seconds until it's worth trying again)
        s.fill(now)
        if id_ in s.held: return True, 0.          # the same request again: don't count it twice
        need = inp + guess
        if need > s.top["tok"]: return False, None          # never fits: too long for this limit
        wait = max((1 - s.level["req"]) / s.rate["req"], (need - s.level["tok"]) / s.rate["tok"], 0.)
        if wait > 0: return False, wait
        s.level["req"] -= 1; s.level["tok"] -= need; s.held[id_] = (need, now + s.lease); return True, 0.
    def end(s, id_, inp, out, now):
        s.fill(now); h = s.held.pop(id_, None)
        if h: s.level["tok"] = min(s.top["tok"], s.level["tok"] + h[0] - inp - out)          # may go below zero if it got longer than expected
if __name__ == "__main__":
    L = Limiter(rpm=60, tpm=60_000); assert [L.start(f"a{i}", 100, 100, 0.)[0] for i in range(16)] == [True] * 15 + [False]; print("15 at once are all right (a quarter of a minute), the 16th has to wait", f"{L.start('a16', 100, 100, 0.)[1]:.1f} s")
    L = Limiter(600, 60_000); assert L.start("x", 5000, 9000, 0.)[0]; ok, w = L.start("y", 2000, 1000, 0.); assert not ok and abs(w - 2.) < 1e-6; L.end("x", 5000, 400, 1.); assert L.start("y", 2000, 1000, 1.)[0]; print(f"tokens set aside: y would have had to wait {w:.1f} s; x got shorter than expected, so y may go after 1 s")
    L = Limiter(600, 60_000, lease=30); L.start("crash", 5000, 9000, 0.); assert not L.start("z", 14_000, 900, 10.)[0]; before = L.level["tok"]; L.fill(31.); assert not L.held; print("a crashed worker never reports back: released after 30 s")
    assert L.start("big", 20_000, 0, 40.) == (False, None); print("larger than the limit ever allows: say so at once, without a waiting time")
    L = Limiter(600, 60_000); L.start("k", 1000, 1000, 0.); v = L.level["tok"]; L.start("k", 1000, 1000, 0.); assert L.level["tok"] == v; print("the same number a second time: not counted twice")
