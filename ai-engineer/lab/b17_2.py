# Purpose: step 2: running a version over the exam, with a cache. A result is stored under (version, its settings, case id, exam fingerprint); the same run a second time takes no model calls. A new version only pays for what's new.
import hashlib, json, os, time
import evalset as E
from b17_1 import load
from lab import ask
C = "/tmp/eval/cache.jsonl"
def key(version, case, fp): return hashlib.sha256(json.dumps([version, case["id"], case["question"], fp]).encode()).hexdigest()[:16]
def run(version, answer, rows, fp):
    store = {}
    if os.path.exists(C): store = {j["k"]: j["a"] for j in map(json.loads, open(C))}
    out, new = [], 0
    with open(C, "a") as f:
        for r in rows:
            k = key(version, r, fp)
            if k not in store: store[k] = answer(r["question"]); f.write(json.dumps({"k": k, "a": store[k]}) + "\n"); new += 1
            out.append({**r, "answer": store[k]})
    return out, new
def v8(q):          # a new version: one sentence. Called on the model directly, so that only our cache stores it
    import lab; m = [{"role": "system", "content": "You are the assistant of the shop Kaveri Home."}, {"role": "user", "content": f"Sources:\n{E.sources(E.search(q, 8))}\n\nQuestion: {q}\nAnswer in exactly one sentence, with the numbers from the sources. If they don't say, answer: I don't know. /no_think"}]
    return lab.llm().create_chat_completion(m, max_tokens=60, temperature=0, seed=0)["choices"][0]["message"]["content"].split("</think>")[-1].strip()
V = {**E.VERSIONS, "v8 + one sentence": v8}
if __name__ == "__main__":
    os.path.exists(C) and os.remove(C); rows, fp = load()
    print("(the model's answers to v3 were already stored by the layer below from topic 90; v8 is new)")
    for v in ("v3 + 8 passages", "v3 + 8 passages", "v8 + one sentence", "v8 + one sentence"): t = time.perf_counter(); out, new = run(v, V[v], rows, fp); print(f"{v:22} {time.perf_counter() - t:6.1f} s   new results: {new:2}")
