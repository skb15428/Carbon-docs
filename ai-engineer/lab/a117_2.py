# Purpose: nobody gets the real key of the provider any more. Each program gets its own from the gateway: only certain models, for a team, can be switched off by itself. And the log: what's in it, and what must not be in it?
import hashlib, json, re, secrets, time
H = lambda k: hashlib.sha256(k.encode()).hexdigest()
class Keys:
    def __init__(s): s.k = {}
    def new(s, team, app, models, days=90): k = "gw-" + secrets.token_urlsafe(24); s.k[H(k)] = dict(team=team, app=app, models=set(models), until=time.time() + days * 86400, on=True); return k          # only the fingerprint is stored; the key is shown once
    def check(s, k, model):
        e = s.k.get(H(k))
        if not e or not e["on"] or time.time() > e["until"]: return 401, None
        return (200, e) if model in e["models"] else (403, e)
    def off(s, app): [e.update(on=False) for e in s.k.values() if e["app"] == app]
HIDE = [(r"[\w.+-]+@[\w-]+\.\w[\w.]*", "<mail>"), (r"\b\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b", "<card>"), (r"(?<!\d)(\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)", "<phone>"), (r"\b(sk|gw|ghp)-[\w-]{16,}", "<key>")]
def mask(t):
    for a, b in HIDE: t = re.sub(a, b, t)
    return t
def line(e, model, route, text, use, ms, code=200): return dict(t=int(time.time()), team=e["team"], app=e["app"], model=model, route=route, tokens_in=use[0], tokens_out=use[1], rupees=round(use[0] * 80e-6 + use[1] * 400e-6, 4), ms=ms, code=code, text=mask(text)[:200])
if __name__ == "__main__":
    K = Keys(); shop, batch = K.new("shop", "chatbot", ["fast", "clever"]), K.new("data", "night-job", ["fast"]); print("a key looks like:", shop[:9] + "…", " stored:", next(iter(K.k))[:12] + "…")
    print("chatbot, model clever:", K.check(shop, "clever")[0]); print("night job, model clever:", K.check(batch, "clever")[0], "(knows him, but he's not allowed)"); print("made-up key:", K.check("gw-guess", "fast")[0]); K.off("night-job"); print("night job after its key was switched off:", K.check(batch, "fast")[0], "  chatbot still:", K.check(shop, "fast")[0])
    print("\none line of the log:\n" + json.dumps(line(K.check(shop, "fast")[1], "fast", "openai/gpt-mini", "Hi, I'm Asha (asha.k@mail.com, 98765 43210), card 4111 1111 1111 1111, where is order 5531?", (812, 190), 940), indent=1, ensure_ascii=False))
