# Purpose: a switch per model and prompt, outside the code: 5% get the new one, always the same people, the service desk's own people first, and back within seconds. And why “random at every request” is a bad idea.
import hashlib
class Flags:
    def __init__(s, rules): s.r = rules
    def pick(s, name, user):
        f = s.r[name]
        if f.get("off"): return f["old"]
        if user in f.get("people", ()): return f["new"]
        return f["new"] if int(hashlib.sha256(f"{name}:{user}".encode()).hexdigest(), 16) % 10_000 < f["share"] * 10_000 else f["old"]          # from the name, not from the dice: always the same answer
if __name__ == "__main__":
    F = Flags({"chat-model": dict(old="large-1", new="large-2", share=.05, people=("ravi@kaveri",))}); U = [f"u{i}" for i in range(20_000)]; got = {u: F.pick("chat-model", u) for u in U}; print(f"20,000 people, 5% wanted: {sum(v == 'large-2' for v in got.values()) / 200:.2f}% get large-2; own people first: ravi → {F.pick('chat-model', 'ravi@kaveri')}"); print("asked again:", all(F.pick("chat-model", u) == got[u] for u in U), "(everybody keeps what he had)")
    F.r["chat-model"]["share"] = .25; more = {u: F.pick("chat-model", u) for u in U}; print(f"raised to 25%: {sum(v == 'large-2' for v in more.values()) / 200:.1f}%; anybody pushed back to the old one? {sum(got[u] == 'large-2' and more[u] == 'large-1' for u in U)}")
    import random; r = random.Random(0); print(f"with dice at every request: a conversation with 6 messages mixes both models in {sum(len({r.random() < .05 for _ in range(6)}) > 1 for _ in range(20_000)) / 200:.0f}% of the cases"); F.r["chat-model"]["off"] = True; print("switch off →", {F.pick("chat-model", u) for u in U}, "without a release")
