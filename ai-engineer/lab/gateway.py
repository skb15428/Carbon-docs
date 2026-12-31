# gateway.py: a small LLM gateway: one API in front of two providers, with fallback, a token budget per user, an exact-match cache and one cost-log line for every request. Used by build B20 and later.
import hashlib, json, time
import httpx
from providers import ntok

PRICES = {"north-large": (80, 400), "south-small": (9, 45)}          # ₹ per million pieces in / out (this book's example prices)

class GatewayError(Exception):
    def __init__(s, status, msg): super().__init__(msg); s.status = status

class Adapter:
    """Translates the gateway's one format (OpenAI style) to one provider's format and back."""
    def __init__(s, name, url, model, key, style): s.name, s.url, s.model, s.key, s.style = name, url, model, key, style
    def request(s, messages, max_tokens, temperature):
        if s.style == "openai":
            return {"model": s.model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature}, {"authorization": f"Bearer {s.key}"}
        system = "\n".join(m["content"] for m in messages if m["role"] == "system")        # Anthropic style: the system text is a field of its own
        return ({"model": s.model, "system": system, "messages": [m for m in messages if m["role"] != "system"], "max_tokens": max_tokens, "temperature": temperature},
                {"x-api-key": s.key})
    def response(s, j):
        if s.style == "openai": return j["choices"][0]["message"]["content"], j["usage"]["prompt_tokens"], j["usage"]["completion_tokens"]
        return "".join(c["text"] for c in j["content"] if c["type"] == "text"), j["usage"]["input_tokens"], j["usage"]["output_tokens"]

def estimate(messages, max_tokens): return sum(ntok(m["content"]) + 4 for m in messages) + max_tokens   # the most a request can cost

class Gateway:
    def __init__(s, routes, budget=None, cache=False, retries=0, timeout=5., fallback_on=(429, 500, 502, 503, 504), reserve=True, ttl=None):
        s.routes, s.budget, s.cache_on, s.retries, s.fallback_on, s.reserve, s.ttl = routes, budget, cache, retries, fallback_on, reserve, ttl
        s.used, s.cache, s.log = {}, {}, []
        s.client = httpx.AsyncClient(timeout=timeout, limits=httpx.Limits(max_connections=200))
    def key(s, model, messages, max_tokens): return hashlib.sha256(json.dumps([model, messages, max_tokens], sort_keys=True).encode()).hexdigest()
    def write(s, **e): s.log.append(dict(t=round(time.time(), 3), **e))
    def usable(s, adapter): return True                       # hooks for a circuit breaker (build B20's exercise)
    def report(s, adapter, ok): pass
    async def chat(s, user, model, messages, max_tokens=100, temperature=0.):
        t0 = time.perf_counter(); ms = lambda: round((time.perf_counter() - t0) * 1000, 1)
        if model not in s.routes: raise GatewayError(404, f"unknown model {model}")
        k = s.key(model, messages, max_tokens) if s.cache_on and temperature == 0 else None      # only answers that would be the same again
        if k and k in s.cache and s.ttl is not None and time.time() - s.cache[k]["at"] > s.ttl: del s.cache[k]   # too old: ask again
        if k and k in s.cache:
            r = dict({x: v for x, v in s.cache[k].items() if x != "at"}, cached=True, fallback=False, cost=0., ms=ms()); s.write(user=user, model=model, provider="cache", input=0, output=0, cost=0., ms=r["ms"], cached=True, fallback=False, status=200); return r
        need = estimate(messages, max_tokens)
        if s.budget is not None:
            left = s.budget - s.used.get(user, 0)
            if need > left: s.write(user=user, model=model, provider="-", input=0, output=0, cost=0., ms=ms(), cached=False, fallback=False, status=429); raise GatewayError(429, f"budget: {left} pieces left today")
            if s.reserve: s.used[user] = s.used.get(user, 0) + need                       # reserve the most it can cost, settle afterwards
        err = None
        try:
            for i, a in enumerate(s.routes[model]):
                if not s.usable(a): err = GatewayError(503, f"{a.name}: skipped"); continue
                for _ in range(1 + s.retries):
                    try:
                        body, headers = a.request(messages, max_tokens, temperature); r = await s.client.post(a.url, json=body, headers=headers)
                    except httpx.TimeoutException: err = GatewayError(504, f"{a.name}: timeout"); s.report(a, False); continue
                    except httpx.TransportError: err = GatewayError(502, f"{a.name}: unreachable"); s.report(a, False); continue
                    s.report(a, r.status_code == 200 or r.status_code not in s.fallback_on)
                    if r.status_code == 200:
                        text, n_in, n_out = a.response(r.json()); pin, pout = PRICES[a.model]; cost = (n_in * pin + n_out * pout) / 1e6
                        if s.budget is not None: s.used[user] = s.used.get(user, 0) + (n_in + n_out) - (need if s.reserve else 0)
                        res = dict(text=text, provider=a.name, model=a.model, input=n_in, output=n_out, cost=cost, cached=False, fallback=i > 0, ms=ms())
                        if k: s.cache[k] = {**{x: res[x] for x in ("text", "provider", "model", "input", "output")}, "at": time.time()}
                        s.write(user=user, model=model, provider=a.name, input=n_in, output=n_out, cost=cost, ms=res["ms"], cached=False, fallback=i > 0, status=200)
                        return res
                    err = GatewayError(r.status_code, f"{a.name}: {r.json()['error']['message']}")
                    if r.status_code not in s.fallback_on: raise err                       # our own mistake (400, 401): another provider won't help
            raise err
        except GatewayError as e:
            if s.budget is not None and s.reserve: s.used[user] -= need                    # nothing was spent: give the reservation back
            s.write(user=user, model=model, provider="-", input=0, output=0, cost=0., ms=ms(), cached=False, fallback=False, status=e.status); raise

def two_routes(north, south):
    n = Adapter("north", north.url, "north-large", "key-n", "openai"); s_ = Adapter("south", south.url, "south-small", "key-s", "anthropic")
    return {"large": [n, s_], "small": [s_, n]}                                                # each model name: first choice, then fallback

def app(gw):
    """The gateway's own HTTP API: OpenAI style, the user in a header."""
    from starlette.applications import Starlette
    from starlette.responses import JSONResponse
    from starlette.routing import Route
    async def chat(req):
        b = await req.json()
        try: r = await gw.chat(req.headers.get("x-user", "anonymous"), b["model"], b["messages"], b.get("max_tokens", 100), b.get("temperature", 0.))
        except GatewayError as e: return JSONResponse({"error": {"message": str(e)}}, e.status)
        return JSONResponse({"model": r["model"], "choices": [{"message": {"role": "assistant", "content": r["text"]}}],
                             "usage": {"prompt_tokens": r["input"], "completion_tokens": r["output"]},
                             "gateway": {k: r[k] for k in ("provider", "cost", "cached", "fallback", "ms")}})
    return Starlette(routes=[Route("/v1/chat/completions", chat, methods=["POST"])])
