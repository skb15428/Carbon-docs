# Purpose: the exercise: the switchman of a split service. Decides for every question: read here and write there, or do it all in one place because it's not worth it? Which reader (least work, counting what it already knows), which writer (enough room for the notes)? And what if a server fails on the way?
KV = .328 / 1000          # GB per token
class Switch:
    def __init__(s, readers, writers, room=70., short=256, speed=14000): s.R = {r: dict(work=0, known={}) for r in readers}; s.W = {w: dict(free=room, people=0) for w in writers}; s.short, s.speed, s.jobs = short, speed, {}
    def place(s, id, start, tokens, out):          # start: name of the common beginning and its length, e.g. ("rules", 1500)
        need = (tokens + out) * KV; W = [w for w, d in s.W.items() if d["free"] >= need]
        if not W: return dict(id=id, do="wait", why="no room at any writer")
        w = min(W, key=lambda w: (s.W[w]["people"], -s.W[w]["free"])); new = lambda r: tokens - min(tokens - 1, s.R[r]["known"].get(start[0], 0)); s.W[w]["free"] -= need; s.W[w]["people"] += 1; j = dict(id=id, writer=w, need=need, tokens=tokens)
        if not s.R or min(new(r) for r in s.R) <= s.short: j.update(do="all at the writer", reader=None)          # hardly anything new to read: the trip isn't worth it
        else: r = min(s.R, key=lambda r: s.R[r]["work"] + new(r)); j.update(do="split", reader=r, new=new(r), first=round((s.R[r]["work"] + new(r)) / s.speed, 2)); s.R[r]["work"] += j["new"]; s.R[r]["known"][start[0]] = start[1]
        s.jobs[id] = j; return j
    def read(s, id): j = s.jobs[id]; s.R[j["reader"]]["work"] -= j["new"]; j["reader"] = None; j["new"] = 0
    def done(s, id): j = s.jobs.pop(id); s.W[j["writer"]]["free"] += j["need"]; s.W[j["writer"]]["people"] -= 1
    def failed(s, name):          # a reader fails: its questions have to be read again by somebody else; a writer: its people lose their notes, so read again as well
        bad = [j for j in s.jobs.values() if name in (j["reader"], j["writer"])]; s.R.pop(name, None); s.W.pop(name, None)
        for j in bad:
            s.jobs.pop(j["id"])
            if j["writer"] in s.W: s.W[j["writer"]]["free"] += j["need"]; s.W[j["writer"]]["people"] -= 1
            if j["reader"] in s.R: s.R[j["reader"]]["work"] -= j["new"]
        return sorted(j["id"] for j in bad)
if __name__ == "__main__":
    s = Switch(["R1", "R2"], ["W1", "W2"]); a = s.place("a", ("rules", 1500), 6000, 300); b = s.place("b", ("rules", 1500), 6000, 300); print("a:", a["do"], a["reader"], "→", a["writer"], f"first token after {a['first']} s\nb:", b["do"], b["reader"], "→", b["writer"]); assert a["reader"] != b["reader"] and a["writer"] != b["writer"]
    s.read("a"); s.read("b"); c = s.place("c", ("rules", 1500), 1600, 100); print("c, 1,600 tokens, 1,500 of them known:", c["do"]); assert c["do"] == "all at the writer"; d = s.place("d", ("x", 0), 250_000, 100); print("d, 250,000 tokens:", d["do"], "–", d["why"]); assert d["do"] == "wait"
    e = s.place("e", ("y", 0), 9000, 200); lost = s.failed(e["reader"]); assert lost == ["e"] and "e" not in s.jobs; again = s.place("e", ("y", 0), 9000, 200); print(f"reader {e['reader']} fails: {lost} is read again by {again['reader']}"); lost = s.failed("W1"); print("writer W1 fails: to be read again:", lost); assert "a" in lost; [s.done(j) for j in list(s.jobs)]; assert all(abs(w["free"] - 70) < 1e-9 and w["people"] == 0 for w in s.W.values()); print("everybody done: all the room is free again")
