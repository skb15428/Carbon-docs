# Purpose: a check that reads the plan before anything happens: what does the change cost a month, are the labels there, does it fit into the limits for cards, is something protected being thrown away?
from ground import Cloud, apply, plan
PRICE = {"model_endpoint": lambda p: p.get("gpus", 0) * 359 * 720, "search_index": lambda p: p.get("copies", 1) * 9000, "database": lambda p: 12000, "bucket": lambda p: 400}
cost = lambda w: sum(PRICE.get(k.split(".")[0], lambda p: 0)(v) for k, v in w.items())
def gate(want, state, cloud, budget, gpus):
    old = {k: s["props"] for k, s in state.items()}; d = cost(want) - cost(old); out = [f"cost: {'+' if d >= 0 else '−'}₹{abs(d):,.0f} a month"]; bad = []
    if d > budget: bad.append(f"more than ₹{budget:,} on top: needs a second yes")
    bad += [f"{k}: label “{t}” missing" for k, v in want.items() for t in ("team", "env") if t not in v]; g = sum(v.get("gpus", 0) for v in want.values())
    if g > gpus: bad.append(f"{g} cards, but only {gpus} allowed in this region: would stop halfway")
    bad += [f"{k} would be deleted and made anew: {w}" for a, k, w in plan(want, state, cloud) if a == "-/+"]; return out + ["  ✗ " + b for b in bad] if bad else out + ["  ✓ may go"]
if __name__ == "__main__":
    T = dict(team="shop", env="live"); C, S = Cloud(dict(gpus=8)), {}; W = {"search_index.docs": dict(dimensions=1024, copies=2, **T), "model_endpoint.chat": dict(gpus=2, **T)}; apply(W, S, C)
    for n, w in (("one more copy of the index", {**W, "search_index.docs": dict(dimensions=1024, copies=3, **T)}), ("a test address “only for today”", {**W, "model_endpoint.tryout": dict(gpus=8, team="shop")}), ("another embedding model", {**W, "search_index.docs": dict(dimensions=512, copies=2, **T)})): print(f"{n}\n  " + "\n  ".join(gate(w, S, C, 100_000, 8)))
    print("\nwithout the check:", end=" ")
    try: apply({**W, "model_endpoint.a": dict(gpus=4, **T), "model_endpoint.b": dict(gpus=4, **T)}, S, C)
    except RuntimeError as e: print(f"{e}; already made before that: {[i for i in C.things][2:]}: half finished")
