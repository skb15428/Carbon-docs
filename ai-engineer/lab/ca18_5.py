# Purpose: the log has to answer “what did this cost?” and “why was the answer wrong?”. But in the texts there are names, numbers and secrets of 60 teams. A burglar gets hold of the whole log database: what does he read? Four ways of keeping a log, 400 calls with 1,000 hidden secrets.
import json, os, random, re, time
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
def calls(n=400, seed=0):
    r = random.Random(seed); L = []
    for i in range(n):
        S = [f"{r.choice(['Asha', 'Ravi', 'Meera', 'Imran', 'Leela'])} {r.choice(['Kulkarni', 'Nair', 'Khan', 'Rao', 'Bose'])}", *r.sample([f"+91 98{r.randrange(10**7, 10**8)}", f"user{r.randrange(9999)}@example.in", f"sk-{r.randrange(16**16):016x}", f"salary {r.randrange(4, 40)} lakh", f"flat {r.randrange(1, 90)}, MG Road", f"diagnosis: {r.choice(['asthma', 'diabetes', 'migraine'])}"], r.choice([1, 1, 2, 2, 2]))]
        L.append(dict(id=i, team=f"team{r.randrange(60)}", model="large", inp=r.randrange(200, 5000), out=r.randrange(20, 900), text=f"Please write to {S[0]} ({', '.join(S[1:])}) about the matter.", secrets=S))
    return L
PATTERNS = [r"\+91 \d+", r"\S+@\S+", r"sk-\w+", r"\b\d{12}\b"]
def masked(t):
    for p in PATTERNS: t = re.sub(p, "[…]", t)
    return t
class Sealed:          # every team has a key of its own; the texts are locked with it, the keys lie somewhere else
    def __init__(s): s.keys, s.rows, s.reads = {}, [], []
    def write(s, c): k = s.keys.setdefault(c["team"], AESGCM.generate_key(128)); n = os.urandom(12); s.rows.append({**{x: c[x] for x in ("id", "team", "model", "inp", "out")}, "n": n, "text": AESGCM(k).encrypt(n, c["text"].encode(), str(c["id"]).encode())})
    def read(s, i, who, why):
        c = s.rows[i]
        if who != c["team"] or not why: return None
        s.reads.append((who, i, why)); return AESGCM(s.keys[c["team"]]).decrypt(c["n"], c["text"], str(c["id"]).encode()).decode()
if __name__ == "__main__":
    C = calls(); N = sum(len(c["secrets"]) for c in C); keep = random.Random(1); S = Sealed(); [S.write(c) for c in C]; few = {c["id"] for c in C if keep.random() < .05}
    ways = {"everything, as it is": [json.dumps(c["text"]) for c in C], "patterns blacked out": [masked(c["text"]) for c in C], "patterns, only every 20th text": [masked(c["text"]) if c["id"] in few else "" for c in C], "locked, a key per team": [str(r["text"]) for r in S.rows]}
    print("the burglar has the whole log database\n\nlog                             | secrets he reads | costs per team visible | text for debugging"); [print(f"{n:32}| {sum(x in t for c, t in zip(C, T) for x in c['secrets']):4} of {N}     | {'yes':22} | {d}") for (n, T), d in zip(ways.items(), ("everybody can", "everybody can, with holes", "rarely there", "the team itself, with a reason"))]
    print("\nwhat the patterns don't see:", ", ".join(sorted({re.sub(r'\d+', '…', x) for c in C for x in c["secrets"] if x in masked(c["text"]) and not x[0].isupper()})[:4]), "and every name")
    a = S.rows[3]; print(f"\nthe team reads its own, reason “ticket 81”: {S.read(3, a['team'], 'ticket 81')}\nanother team: {S.read(3, 'team-x', 'curious')} | without a reason: {S.read(3, a['team'], '')} | noted: {S.reads}"); t = time.perf_counter(); [S.write(c) for c in C]; print(f"locking takes {(time.perf_counter() - t) / 400 * 1e6:.0f} µs per call"); del S.keys[a["team"]]; print("team asks to be forgotten → key thrown away: its texts are unreadable, the sums are still right")
