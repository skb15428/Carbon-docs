# Purpose: solution to the exercise: the recorder in the car. It always remembers the last ten seconds; if something happens it keeps ten seconds before and five after. Overlapping ones become one clip, and if there isn't enough room the less important ones go.
from collections import deque
class Recorder:
    def __init__(s, before=10., after=5., longest=30., room=100): s.b, s.a, s.max, s.room, s.ring, s.open, s.kept, s.lost, s.last = before, after, longest, room, deque(), None, [], 0, -1.
    def frame(s, t, x):
        s.ring.append((t, x))
        while s.ring and s.ring[0][0] < t - s.b: s.ring.popleft()
        if s.open:
            s.open["frames"].append((t, x))
            if t >= s.open["until"]: s._close()
    def trigger(s, t, why, weight=1.):          # also twice shortly after one another, also while one's running
        if s.open and t <= s.open["until"]: s.open["until"] = min(max(s.open["until"], t + s.a), s.open["from"] + s.max); s.open["why"].append(why); s.open["weight"] = max(s.open["weight"], weight); return
        s.open and s._close(); s.open = dict(why=[why], weight=weight, frames=[f for f in s.ring if f[0] > s.last], until=t + s.a); s.open["from"] = s.open["frames"][0][0] if s.open["frames"] else t          # nothing that's in the clip before already
    def _close(s): s.last = s.open["frames"][-1][0] if s.open["frames"] else s.last; s.kept.append(s.open); s.open = None; s._tidy()
    def _tidy(s):
        while sum(len(c["frames"]) for c in s.kept) > s.room: w = min(s.kept, key=lambda c: (c["weight"], c["from"])); s.kept.remove(w); s.lost += 1          # the least important, and among equals the oldest
if __name__ == "__main__":
    R = Recorder(room=10_000); T = [i * .1 for i in range(3000)]; ev = {30.: ("brakes", 2.), 33.: ("unsure", 1.), 100.: ("cow?", 5.), 200.: ("unsure", 1.), 204.: ("unsure", 1.), 208.: ("unsure", 1.), 212.: ("unsure", 1.), 216.: ("unsure", 1.), 220.: ("unsure", 1.)}
    for t in T: t = round(t, 1); R.frame(t, "picture"); t in ev and R.trigger(t, *ev[t])
    for c in R.kept: f = c["frames"]; print(f"clip {f[0][0]:5.1f} to {f[-1][0]:5.1f} s, {len(f)} pictures, weight {c['weight']}, because of {c['why']}")
    a, b, c = R.kept[:3]; assert (a["frames"][0][0], a["frames"][-1][0]) == (20., 38.) and a["why"] == ["brakes", "unsure"] and a["weight"] == 2.; assert (b["frames"][0][0], b["frames"][-1][0]) == (90., 105.); assert c["frames"][-1][0] - c["frames"][0][0] <= 30.2; ts = [t for t, _ in a["frames"]]; assert ts == sorted(set(ts)); every = [t for k in R.kept for t, _ in k["frames"]]; assert len(every) == len(set(every))
    Q = Recorder(room=320)
    for t in T: t = round(t, 1); Q.frame(t, 0); t in ev and Q.trigger(t, *ev[t])
    print("with little room:", [(c["why"][0], c["weight"]) for c in Q.kept], "| given up:", Q.lost); assert ("cow?", 5.) in [(c["why"][0], c["weight"]) for c in Q.kept] and Q.lost >= 1; Z = Recorder(); Z.trigger(0., "at once"); Z.frame(5.0, 1); assert Z.kept and len(Z.kept[0]["frames"]) == 1; print("everything right")
