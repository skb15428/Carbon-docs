# Purpose: the heart of a gateway as an exercise: check the key, the model, the budget; go through the routes in order; write everything down; never pass the provider's key or a stack trace to the outside.
import hashlib, time
H = lambda k: hashlib.sha256(k.encode()).hexdigest()
class Down(Exception): pass
class Gateway:
    def __init__(s, routes, keys, budget, clock=time.time): s.routes, s.keys, s.budget, s.clock = routes, {H(k): v for k, v in keys.items()}, budget, clock; s.spent, s.log, s.bad, s.until = {}, [], {}, {}
    def ask(s, key, model, text, private=False):
        e = s.keys.get(H(key))
        if not e: return dict(code=401, error="unknown key")
        if model not in e["models"]: return s.end(e, model, None, 403, error=f"{model} isn't enabled for {e['team']}")
        if s.spent.get(e["team"], 0) >= s.budget[e["team"]]: return s.end(e, model, None, 429, error="monthly budget used up")
        for name, fn, price, home in s.routes[model]:
            if private and not home: continue          # these texts mustn't leave the house: not even in an emergency
            if s.clock() < s.until.get(name, 0): continue
            try: out, tin, tout = fn(text)
            except Down:
                s.bad[name] = s.bad.get(name, 0) + 1
                if s.bad[name] >= 3: s.until[name] = s.clock() + 30; s.bad[name] = 0
                continue
            s.bad[name] = 0; cost = tin * price[0] / 1e6 + tout * price[1] / 1e6; s.spent[e["team"]] = s.spent.get(e["team"], 0) + cost; return s.end(e, model, name, 200, text=out, cost=cost)
        return s.end(e, model, None, 503, error="no provider available, please try again in a moment")
    def end(s, e, model, route, code, **k): s.log.append(dict(team=e["team"], app=e["app"], model=model, route=route, code=code, cost=k.get("cost", 0))); return dict(code=code, route=route, **{x: v for x, v in k.items() if x != "cost"})
if __name__ == "__main__":
    now = [0.]; up = {"a": True, "b": True, "own": True}; calls = []
    def prov(n):
        def f(t):
            calls.append(n)
            if not up[n]: raise Down("Bearer sk-real-secret refused at 10.0.0.7")
            return f"{n}: 1.7 litres", 1000, 100
        return f
    G = Gateway({"fast": [("a", prov("a"), (80, 400), False), ("b", prov("b"), (90, 450), False), ("own", prov("own"), (15, 60), True)]}, {"k-shop": dict(team="shop", app="chat", models={"fast"})}, {"shop": 1.0}, clock=lambda: now[0])
    assert G.ask("wrong", "fast", "x")["code"] == 401 and G.ask("k-shop", "clever", "x")["code"] == 403; print("401 and 403: no provider was asked:", calls == [])
    assert G.ask("k-shop", "fast", "x")["route"] == "a"; up["a"] = False; r = [G.ask("k-shop", "fast", "x")["route"] for _ in range(4)]; assert r == ["b"] * 4 and calls.count("a") == 4; print("a is down: b answers, and after three mistakes a isn't even asked any more")
    now[0] = 31; up["a"] = True; assert G.ask("k-shop", "fast", "x")["route"] == "a"; print("30 seconds later: back to a")
    assert G.ask("k-shop", "fast", "x", private=True)["route"] == "own"; up["own"] = False; r = G.ask("k-shop", "fast", "x", private=True); assert r["code"] == 503 and "secret" not in str(r) and "10.0" not in str(r); print("private text: only the own model, rather no answer than a foreign one:", r["error"])
    while (r := G.ask("k-shop", "fast", "x"))["code"] == 200: pass
    assert r["code"] == 429 and G.spent["shop"] < 1.2; print(f"budget ₹1: stopped at ₹{G.spent['shop']:.2f}; lines in the log: {len(G.log)}")
