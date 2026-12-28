# Purpose: the exercise: a prefix cache as in a real engine: pages of 16 tokens, name = fingerprint of everything up to there, salt per customer (so that nobody can feel out other people's prompts), and whoever is in use can't be thrown out.
import hashlib
from collections import OrderedDict
class PrefixCache:
    def __init__(s, pages, size=16): s.pages, s.size, s.d, s.busy = pages, size, OrderedDict(), {}
    def names(s, ids, salt=""):
        h = salt.encode(); out = []
        for i in range(0, len(ids) - s.size + 1, s.size): h = hashlib.sha256(h + repr(tuple(ids[i:i + s.size])).encode()).digest(); out.append(h)
        return out
    def start(s, ids, salt=""):          # returns (known tokens, ticket). At least one token always has to be read, otherwise there'd be no next one
        N = s.names(ids, salt); k = 0
        while k < len(N) and N[k] in s.d: k += 1
        for h in N: s.busy[h] = s.busy.get(h, 0) + 1; s.d[h] = 1; s.d.move_to_end(h)
        while len(s.d) > s.pages:
            v = next((h for h in s.d if not s.busy.get(h)), None)
            if v is None: break          # everything is in use: allowed to be a little over for a moment
            del s.d[v]
        return min(k * s.size, len(ids) - 1), N
    def end(s, ticket):
        for h in reversed(ticket):          # the back pages count as older: a beginning is worth more than an end
            s.busy[h] -= 1; s.busy[h] or s.busy.pop(h); s.d.move_to_end(h)
        while len(s.d) > s.pages and (v := next((h for h in s.d if not s.busy.get(h)), None)): del s.d[v]
if __name__ == "__main__":
    c = PrefixCache(100); sys_ = list(range(800)); a, t = c.start(sys_ + [1] * 50); b, u = c.start(sys_ + [2] * 50); print("first request:", a, "known; second with the same beginning:", b); assert (a, b) == (0, 800)
    k, v = c.start(sys_[:-1] + [9] + [2] * 50); assert k == 784; x, w = c.start([7] + sys_); assert x == 0; print("last word of the beginning changed:", k, "known; one word put in front:", x); [c.end(q) for q in (t, u, v, w)]
    k, t = c.start(sys_ + [3] * 50, salt="other customer"); assert k == 0; c.end(t); print("same beginning, other customer with a salt of their own:", k, "known"); k, t = c.start(list(range(64))); assert k == 63 or k == 0; c.end(t)
    c = PrefixCache(60); k, t = c.start(sys_); [c.end(c.start(list(range(1000 * i, 1000 * i + 320)))[1]) for i in range(2, 9)]; k2, t2 = c.start(sys_); assert k2 == 799; print("while it's in use nobody throws the beginning out:", k2, "of 800 known"); c.end(t); c.end(t2); [c.end(c.start(list(range(1000 * i, 1000 * i + 320)))[1]) for i in range(10, 16)]; k3, _ = c.start(sys_); assert k3 < 800 and len(c.d) <= 110; print("unused, and others need the room:", k3, "known")
