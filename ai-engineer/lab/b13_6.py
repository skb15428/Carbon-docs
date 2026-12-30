# Purpose: step 6: a trace. Every model call and every tool call becomes a span with start, end, size and content; one task as a tree, then where the time goes across all 24.
import json, time
import b13_2, desk
from lab import llm
SPANS = []
def span(kind, name, f, *a, **k):
    t = time.perf_counter(); out = f(*a, **k); SPANS.append({"kind": kind, "name": name, "ms": (time.perf_counter() - t) * 1000, "in": str(a or k)[:60], "out": str(out)[:60]}); return out
def traced_model(m):
    import lab; key = len(lab._c); t = time.perf_counter(); out = b13_2.model(m); ms = (time.perf_counter() - t) * 1000
    n = sum(len(llm().tokenize(x["content"].encode(), add_bos=False)) for x in m); SPANS.append({"kind": "model", "name": out["tool"], "ms": ms, "pieces": n, "in": m[-1]["content"][:50], "out": json.dumps(out)[:60]}); return out
if __name__ == "__main__":
    import lab, os; old = lab.chat
    def fresh(*a, **k):          # measure the real time: switch off the answers stored on disk for this run
        lab_dir = lab.DIR; r = lab.llm().create_chat_completion([dict(x, content=x["content"] + (" /no_think" if x is a[0][-1] and x["role"] == "user" else "")) for x in a[0]], max_tokens=k.get("max_tokens", 120), temperature=0, seed=0, response_format=k.get("response_format"))["choices"][0]["message"]["content"]; return r.split("</think>")[-1].strip()
    b13_2.chat = fresh; orig = dict(b13_2.REG)
    for n, r in orig.items(): b13_2.REG[n] = dict(r, run=(lambda n, f: lambda **a: span("tool", n, f, **a))(n, r["run"]))
    a, s, db, m = b13_2.run("Cancel order 1060 and give me my money back.", decide=traced_model, hints=True); print("task: Cancel order 1060 and give me my money back.")
    for x in SPANS: print(f"   {'model' if x['kind'] == 'model' else '  tool'} {x['name']:11} {x['ms']:7.0f} ms  {('%d pieces in' % x['pieces']) if 'pieces' in x else '':15} → {x['out']}")
    SPANS.clear(); [b13_2.run(t, decide=traced_model, hints=True) for t, n, c in desk.TASKS[:12]]; M = sum(x["ms"] for x in SPANS if x["kind"] == "model"); T = sum(x["ms"] for x in SPANS if x["kind"] == "tool"); open("/tmp/trace.jsonl", "w").write("\n".join(map(json.dumps, SPANS)))
    print(f"\n12 tasks: {len(SPANS)} spans, model {M / 1000:.1f} s, tools {T / 1000:.2f} s = {T / (M + T):.1%} of the time; the trace file is {os.path.getsize('/tmp/trace.jsonl') / 1024:.0f} KB")
