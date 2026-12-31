# Purpose: tokens, cost and time: all 60 shop questions through the traced assistant; then the numbers read straight from the spans: where the time goes, what a request costs, and which requests cost most.
import json, numpy as np
from b21_1 import answer, spans, llm, rag
from shop import Q, right, refused

llm(); rag.scores("warm up"); rows = []
for i, (q, want, src, kind) in enumerate(Q):
    text, tid = answer(q, user=f"user{i % 7}")
    S = {s.name: s for s in spans.get_finished_spans() if s.context.trace_id == tid}; g = S["llm.generate"].attributes
    ok = refused(text) if kind in ("no answer", "staff") else right(text, want)
    rows.append(dict(trace=f"{tid:032x}", i=i, q=q, kind=kind, want=want, src=src, answer=text, ok=ok, ids=list(S["retrieve.search"].attributes["retrieval.ids"]),
                     ms={n: (s.end_time - s.start_time) / 1e6 for n, s in S.items()}, pin=g["gen_ai.usage.input_tokens"], pout=g["gen_ai.usage.output_tokens"], cost=g["app.cost_inr"]))
json.dump(rows, open("/tmp/traces.json", "w"))
tot = sum(r["ms"]["chat.request"] for r in rows)
print("step             | median   | slowest 5% | share of all time")
for n in ("retrieve.embed", "retrieve.search", "prompt.build", "llm.generate", "answer.check", "chat.request"):
    d = [r["ms"][n] for r in rows]; print(f"{n:16} | {np.median(d):6.0f} ms | {np.percentile(d, 95):7.0f} ms | {sum(d) / tot:6.1%}")
pin, pout, cost = np.array([r["pin"] for r in rows]), np.array([r["pout"] for r in rows]), np.array([r["cost"] for r in rows])
print(f"\npieces in: median {np.median(pin):.0f}, most {pin.max()}; out: median {np.median(pout):.0f}, most {pout.max()}")
print(f"₹ per request at ₹80/₹400 per million: median {np.median(cost):.4f}, total for 60 {cost.sum():.3f}; reading is {(pin * 80).sum() / (pin * 80 + pout * 400).sum():.0%} of the cost")
print(f"right: {sum(r['ok'] for r in rows)} of 60")
print("\nthe 3 slowest requests:")
for r in sorted(rows, key=lambda r: -r["ms"]["chat.request"])[:3]:
    print(f"  {r['ms']['chat.request']:5.0f} ms  {r['pin']:4} in {r['pout']:3} out  {'right' if r['ok'] else 'WRONG'}  “{r['q'][:46]}”")
