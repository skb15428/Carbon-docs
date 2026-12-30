# Purpose: solution to the exercise: a small vector database that survives a crash. First into the log, then into the notebook; full notebooks become fixed pieces; deleting is a note; a question sees one fixed state, even while things are being merged.
import json, os, tempfile, numpy as np
class Store:
    def __init__(s, folder, full=100):
        s.dir, s.full, s.pieces, s.note, s.gone = folder, full, [], {}, {}; s.n = 0          # gone: id → from which number on it's deleted or replaced
        for f in sorted(f for f in os.listdir(folder) if f.endswith(".npz")): z = np.load(f"{folder}/{f}"); s.pieces.append((z["ids"], z["nr"], z["X"]))
        s.n = max([int(p[1].max()) for p in s.pieces] + [0]); p = f"{folder}/log"
        for l in open(p) if os.path.exists(p) else []:          # after a crash: play the log again
            try: e = json.loads(l)
            except ValueError: break          # the last line's only half written: it had never been confirmed
            s._do(e)
        s.log = open(p, "a")
    def _do(s, e): s.n = max(s.n, e["nr"]); s.gone[e["id"]] = e["nr"]; s.note.pop(e["id"], None); e["x"] is not None and s.note.__setitem__(e["id"], (e["nr"], np.array(e["x"], "float32")))
    def _write(s, i, x):
        e = dict(nr=s.n + 1, id=i, x=x); s.log.write(json.dumps(e) + "\n"); s.log.flush(); os.fsync(s.log.fileno()); s._do(e)          # only now is it “saved”
        if len(s.note) >= s.full: s.close_note()
    def put(s, i, x): x = np.array(x, float); s._write(i, (x / np.linalg.norm(x)).round(6).tolist())
    def delete(s, i): s._write(i, None)
    def close_note(s): I = sorted(s.note); s._piece(np.array(I), np.array([s.note[i][0] for i in I]), np.stack([s.note[i][1] for i in I])); s.note = {}
    def _piece(s, ids, nr, X): f = f"{s.dir}/{int(nr.max()):09}.npz"; np.savez(f + ".tmp.npz", ids=ids, nr=nr, X=X); os.replace(f + ".tmp.npz", f); s.pieces = s.pieces + [(ids, nr, X)]
    def merge(s):          # all the pieces become one, without the dead ones; whoever's searching at the moment still has the old list
        old = s.pieces; ids, nr, X = (np.concatenate(a) for a in zip(*old)); ok = np.array([s.gone.get(int(i), 0) <= n for i, n in zip(ids, nr)]); F = [f for f in os.listdir(s.dir) if f.endswith(".npz")]; s.pieces = []; s._piece(ids[ok], nr[ok], X[ok]); keep = f"{int(nr[ok].max()):09}.npz"; [os.remove(f"{s.dir}/{f}") for f in F if f != keep]
    def search(s, q, k=5):
        q = np.array(q, "float32"); q /= np.linalg.norm(q); P, note, R = s.pieces, dict(s.note), []
        for ids, nr, X in P: S = X @ q; R += [(float(S[j]), int(ids[j])) for j in np.argsort(-S)[:k * 4 + 20] if s.gone.get(int(ids[j]), 0) <= nr[j]]
        R += [(float(x @ q), i) for i, (_, x) in note.items()]; return [i for _, i in sorted(R, reverse=True)[:k]]
if __name__ == "__main__":
    r = np.random.default_rng(0); d = tempfile.mkdtemp(); s = Store(d); V = {i: r.normal(size=16) for i in range(350)}; [s.put(i, x) for i, x in V.items()]; print(f"350 saved: {len(s.pieces)} pieces, {len(s.note)} in the notebook; most similar to number 7: {s.search(V[7], 1)}"); assert all(s.search(V[i], 1) == [i] for i in (0, 120, 349))
    s.delete(7); V[8] = r.normal(size=16); s.put(8, V[8]); assert 7 not in s.search(V[7], 5) and s.search(V[8], 1) == [8]; open(f"{d}/log", "a").write('{"nr": 999, "id": 5, "x": [0.1, 0.'); t = Store(d); assert t.search(V[8], 1) == [8] and 7 not in t.search(V[7], 5) and t.search(V[5], 1) == [5]; print("crash in the middle of writing, started again: everything confirmed is there, the half line isn't")
    P = t.pieces; before = sum(len(p[0]) for p in P); t.merge(); assert len(t.pieces) == 1 and all(t.search(V[i], 1) == [i] for i in range(0, 350, 7) if i != 7) and len(P) == 3; print(f"merged: {before} → {len(t.pieces[0][0])} lines, 1 piece; whoever was still searching has kept his {len(P)} old ones"); print("everything right")
