# Purpose: one format for three providers. Each has things the others don't have, or calls them something else. What gets lost on the way there and back? 300 random conversations, translated by a careless and by a careful gateway; the careful one would rather say no than drop something quietly.
import json, random
def conversation(r):          # our own format: what the company's programs send
    m = [{"role": "system", "text": "You help customers."}, {"role": "user", "text": "Where's order KV-7?"}]
    if r.random() < .5: m += [{"role": "assistant", "calls": [{"id": "c1", "name": "status", "args": {"order": "KV-7"}}]}, {"role": "tool", "id": "c1", "text": "on its way"}]
    if r.random() < .2: m[1]["image"] = "photo.png"
    q = {"messages": m, "max": 300}
    for k, v, p in (("schema", {"type": "object"}, .3), ("think", "high", .25), ("keep_prefix", True, .4), ("stop", ["END"], .15), ("seed", 7, .1), ("logprobs", True, .08)): r.random() < p and q.__setitem__(k, v)
    return q
KNOWS = {"A": {"schema", "think", "stop", "seed", "logprobs", "image", "calls", "keep_prefix"}, "B": {"think", "keep_prefix", "stop", "image", "calls", "schema"}, "C": {"schema", "think", "image", "calls", "stop"}}          # what each provider can do (invented, but typical: there's always something missing)
def uses(q): return {k for k in q if k not in ("messages", "max")} | ({"image"} if any("image" in m for m in q["messages"]) else set()) | ({"calls"} if any("calls" in m for m in q["messages"]) else set())
def there(q, p, careless):          # into the provider's format
    if not careless and (miss := uses(q) - KNOWS[p] - {"keep_prefix"}): raise ValueError(f"{p} can't do: {', '.join(sorted(miss))}")          # keep_prefix only saves money: without it the answer's the same
    S, M = [], []
    for m in q["messages"]:
        if p != "A" and m["role"] == "system": S.append(m["text"]); continue          # B and C have a field of their own for it
        if careless: M.append({"role": {"tool": "user"}.get(m["role"], m["role"]), "content": m.get("text", "")})          # everything becomes plain text: calls, their number and pictures are gone
        elif p == "A": M.append({"role": m["role"], "content": m.get("text"), "tool_calls": m.get("calls"), "tool_call_id": m.get("id"), "image_url": m.get("image")})
        elif p == "B": M.append({"role": {"tool": "user"}.get(m["role"], m["role"]), "content": [x for x in ({"type": "text", "text": m["text"]} if m.get("text") and m["role"] != "tool" else None, {"type": "image", "source": m["image"]} if "image" in m else None, {"type": "tool_result", "tool_use_id": m["id"], "content": m["text"]} if m["role"] == "tool" else None, *({"type": "tool_use", "id": c["id"], "name": c["name"], "input": c["args"]} for c in m.get("calls", []))) if x]})
        else: M.append({"role": {"assistant": "model", "tool": "function"}.get(m["role"], m["role"]), "parts": [x for x in ({"text": m["text"]} if m.get("text") and m["role"] != "tool" else None, {"inline_data": m["image"]} if "image" in m else None, {"functionResponse": {"id": m["id"], "response": m["text"]}} if m["role"] == "tool" else None, *({"functionCall": c} for c in m.get("calls", []))) if x]})
    return {"system": S, "messages": M, **{k: v for k, v in q.items() if k in KNOWS[p] and not (careless and k in ("think", "schema", "keep_prefix"))}}
def survives(q, w): s = json.dumps(w); return {k: (("status" in s and "c1" in s) if k == "calls" else "photo.png" in s if k == "image" else k in w) for k in uses(q)}          # what of it has really arrived?
if __name__ == "__main__":
    r = random.Random(0); Q = [conversation(r) for _ in range(300)]; print("gateway   | provider | arrived complete | something missing, nobody's told | refused with a reason | only dearer (prefix)")
    for n, careless in (("careless", True), ("careful", False)):
        for p in "ABC":
            full = quiet = no = dear = 0
            for q in Q:
                try: miss = {k for k, ok in survives(q, there(q, p, careless)).items() if not ok}
                except ValueError: no += 1; continue
                full += not miss; dear += miss == {"keep_prefix"}; quiet += bool(miss - {"keep_prefix"})
            print(f"{n:9} | {p:8} | {full / 300:16.0%} | {quiet / 300:33.0%} | {no / 300:21.0%} | {dear / 300:.0%}")
    can = [sum(not (uses(q) - KNOWS[p] - {"keep_prefix"}) for p in "ABC") for q in Q]; print(f"\nhow many providers can answer a question? all three {can.count(3) / 300:.0%}, two {can.count(2) / 300:.0%}, only one {can.count(1) / 300:.0%} → for those there's no way out if it's down")
