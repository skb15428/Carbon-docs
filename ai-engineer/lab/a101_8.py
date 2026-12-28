# Purpose: the exercise: a service for picture orders. Takes orders, checks before and after painting, remembers everything needed to make the same picture again, marks it, doesn't pay twice for the same order, and never sends out anything unchecked.
import hashlib, json, re
class Studio:
    NEVER, ASK = r"\b(passport|banknote|currency|nude|deepfake)\b", r"\b(like|style of|looks like) [A-Z]\w+"
    def __init__(s, paint, check, limit=10): s.paint, s.check, s.limit, s.jobs, s.used = paint, check, limit, {}, {}
    def order(s, user, prompt, seed=None, model="painter-2", steps=28, guide=4.):
        p = " ".join(prompt.split()); seed = int(hashlib.sha256((user + p).encode()).hexdigest()[:6], 16) if seed is None else seed; recipe = dict(model=model, prompt=p, seed=seed, steps=steps, guide=guide); key = hashlib.sha256(json.dumps(recipe, sort_keys=True).encode()).hexdigest()[:12]
        if key in s.jobs and s.jobs[key]["user"] == user: return {**s.jobs[key], "note": "already painted, no new cost"}
        job = s.jobs[key] = dict(id=key, user=user, recipe=recipe, state="new", picture=None, why="")
        if re.search(s.NEVER, p, re.I): return s.close(job, "refused", "not allowed")
        if re.search(s.ASK, p): return s.close(job, "to a person", "names someone: may we do that?")
        if s.used.get(user, 0) >= s.limit: return s.close(job, "refused", "limit for today reached")
        for t in range(2):          # a failure is tried once more with another seed; it isn't charged
            try: pic = s.paint({**recipe, "seed": seed + t})
            except TimeoutError: job["why"] = "timeout"; continue
            if not s.check(pic): job["why"] = "check after painting"; continue
            job["recipe"]["seed"] = seed + t; s.used[user] = s.used.get(user, 0) + 1; job["picture"] = pic; job["label"] = f"AI-generated; {model}; {key}"; return s.close(job, "ready", "")
        return s.close(job, "failed", job["why"])
    def close(s, job, state, why): job["state"], job["why"] = state, why; return job
    def again(s, key): r = s.jobs[key]["recipe"]; return s.paint(r)
if __name__ == "__main__":
    calls = []
    def paint(r): calls.append(r); assert "slow" not in r["prompt"] or r["seed"] % 2 or (_ for _ in ()).throw(TimeoutError()); return f"<{r['prompt']}|{r['seed']}>"
    s = Studio(paint, check=lambda p: "bad" not in p); P = lambda j: print(f"  {j['recipe']['prompt'][:34]:34} → {j['state']:12} {j['why']}{j.get('note', '')}"); a = s.order("asha", "a blue kettle on a table"); P(a); b = s.order("asha", "a  blue kettle on a table"); P(b); assert a["id"] == b["id"] and len(calls) == 1 and s.used["asha"] == 1
    assert s.again(a["id"]) == a["picture"] and "AI-generated" in a["label"]; c = s.order("asha", "a copy of my passport"); P(c); assert c["state"] == "refused" and len(calls) == 2; d = s.order("asha", "a mixer in the style of Picasso"); P(d); assert d["state"] == "to a person"
    e = s.order("ravi", "slow kettle", seed=4); P(e); assert e["state"] == "ready" and e["recipe"]["seed"] == 5; f = s.order("ravi", "a bad picture"); P(f); assert f["state"] == "failed" and f["picture"] is None and s.used["ravi"] == 1; s.limit = 1; g = s.order("ravi", "a red kettle"); P(g); assert g["state"] == "refused"
