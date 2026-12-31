# Purpose: step 4: cost and latency per task. All 26 customer messages through the workflow graph and through the free agent loop, metered: model calls, tokens, seconds, tool calls, and rupees per task at hosted-model prices. Where does each design spend its time?
import asyncio, json, os, statistics as st
from refund_agent import pct, run_all
def report(name, R):
    m = [r["meter"] for r in R]; sec = [x["seconds"] for x in m]; tin = [x["tokens_in"] for x in m]; tout = [x["tokens_out"] for x in m]
    print(f"{name}: 26 tasks\n  seconds per task  p50 {pct(sec, .5):.1f}   p95 {pct(sec, .95):.1f}   max {max(sec):.1f}   (a person's approval time not counted)")
    print(f"  per task, average: {st.mean(x['model_calls'] for x in m):.1f} model calls, {st.mean(x['tool_calls'] for x in m):.1f} tool calls, {st.mean(tin):.0f} tokens in, {st.mean(tout):.0f} out")
    print(f"  where the time goes: model {sum(x['model_s'] for x in m) / sum(sec):.1%}, MCP tools {sum(x['tool_ms'] for x in m) / 1000 / sum(sec):.1%}, the rest (graph, checks) {1 - (sum(x['model_s'] for x in m) + sum(x['tool_ms'] for x in m) / 1000) / sum(sec):.1%}")
    by = {}
    for x in m:
        for n, s in x["by_node"].items(): by[n] = by.get(n, 0) + s
    print("  model time by node:", ", ".join(f"{n} {s / sum(by.values()):.0%}" for n, s in by.items()))
    for k in ("large", "small"): print(f"  rupees per task, {k} hosted model: {st.mean(x['rupees'][k] for x in m):.3f}  → per 1,000 tasks ₹{1000 * st.mean(x['rupees'][k] for x in m):,.0f}")
    return {"p50": pct(sec, .5), "p95": pct(sec, .95), "tokens_in": st.mean(tin), "tokens_out": st.mean(tout), "model_calls": st.mean(x["model_calls"] for x in m), "tool_calls": st.mean(x["tool_calls"] for x in m), "per_1000": {k: 1000 * st.mean(x["rupees"][k] for x in m) for k in ("large", "small")}}
async def main():
    W = await run_all("workflow"); F = await run_all("free"); out = {"workflow": report("workflow graph", W)}; print(); out["free"] = report("free agent loop", F)
    print("\nby what happened (workflow): " + "; ".join(f"{d} {st.mean(r['meter']['seconds'] for r in W if r['decision'] == d):.1f} s over {sum(r['decision'] == d for r in W)}" for d in ("refund", "refuse", "ask", "handoff")))
    w, f = out["workflow"], out["free"]; print(f"the free loop against the workflow: {f['tokens_in'] / w['tokens_in']:.1f}× the tokens in, {f['p50'] / w['p50']:.1f}× the p50 time, {f['per_1000']['large'] / w['per_1000']['large']:.1f}× the cost")
    os.makedirs("/tmp/b34", exist_ok=True); json.dump(out, open("/tmp/b34/cost.json", "w"), indent=1)
asyncio.run(main())
