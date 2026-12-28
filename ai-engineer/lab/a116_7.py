# Purpose: a register for additions as an exercise: only the owner gets his, only with the base model it was made for, new versions first for a share of the questions, back in one call, and nothing is thrown off the card that somebody's using.
import hashlib
class Register:
    def __init__(s, base, slots=2): s.base, s.slots, s.V, s.live, s.trial, s.card, s.log = base, slots, {}, {}, {}, {}, []
    def add(s, owner, name, version, base, data): s.V[owner, name, version] = dict(base=base, finger=hashlib.sha256(data).hexdigest(), data=data); s.live.setdefault((owner, name), version)
    def try_out(s, owner, name, version, share): s.trial[owner, name] = (version, share)
    def go(s, owner, name, version): s.log.append((owner, name, s.live[owner, name], version)); s.live[owner, name] = version; s.trial.pop((owner, name), None)
    def back(s, owner, name): v = next(l[2] for l in reversed(s.log) if l[:2] == (owner, name)); s.live[owner, name] = v; s.trial.pop((owner, name), None); return v
    def pick(s, who, name, user):          # who comes from the signed-in key, never from the request
        k = (who, name)
        if k not in s.live: raise PermissionError(f"{who} has no addition “{name}”")
        v, share = s.trial.get(k, (None, 0)); h = int(hashlib.md5(f"{name}{user}".encode()).hexdigest(), 16) % 100; v = v if v and h < share else s.live[k]; e = s.V[who, name, v]
        if e["base"] != s.base: raise ValueError(f"made for {e['base']}, running is {s.base}")
        if hashlib.sha256(e["data"]).hexdigest() != e["finger"]: raise ValueError("file damaged")
        return who, name, v
    def start(s, key):
        if key not in s.card:
            if len(s.card) >= s.slots:
                old = next((k for k, u in s.card.items() if u == 0), None)
                if old is None: return False          # all in use: wait
                del s.card[old]
            s.card[key] = 0
        u = s.card.pop(key); s.card[key] = u + 1; return True
    def stop(s, key): s.card[key] -= 1
if __name__ == "__main__":
    R = Register("llama-8b@v1"); [R.add(o, "letters", 1, "llama-8b@v1", o.encode()) for o in ("kite", "milo", "zara")]; assert R.pick("kite", "letters", "u1") == ("kite", "letters", 1)
    try: R.pick("milo", "orders", "u1"); assert 0
    except PermissionError as e: print("foreign or unknown:", e)
    R.add("kite", "letters", 2, "llama-8b@v1", b"new"); R.try_out("kite", "letters", 2, 10); n = sum(R.pick("kite", "letters", f"u{i}")[2] == 2 for i in range(2000)); assert 120 < n < 280 and R.pick("kite", "letters", "u7") == R.pick("kite", "letters", "u7"); print(f"trial with 10%: {n} of 2,000 people, each always the same version")
    R.go("kite", "letters", 2); assert R.pick("kite", "letters", "u1")[2] == 2; assert R.back("kite", "letters") == 1 and R.pick("kite", "letters", "u1")[2] == 1; print("live, then back to version", R.pick("kite", "letters", "u1")[2])
    a, b, c = [R.pick(o, "letters", "u") for o in ("kite", "milo", "zara")]; assert R.start(a) and R.start(b) and not R.start(c); R.stop(a); assert R.start(c) and b in R.card; print("two places, both in use: the third one waits until one is free")
    R.base = "llama-8b@v2"
    try: R.pick("kite", "letters", "u1"); assert 0
    except ValueError as e: print("wrong base model:", e)
