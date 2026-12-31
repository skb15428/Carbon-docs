# Purpose: step 2: the tools, through MCP. The refund server as a separate process over stdin/stdout: what it offers, how long a call takes, and the limits it keeps by itself, whatever the agent sends. Then a tool error travelling back into the graph.
import asyncio, time
from refund_agent import build_workflow, pct, run_task, server
from refund_data import TASKS
from refund_mcp import sign
async def main():
    t = time.perf_counter()
    async with server(sandbox=False, REFUND_CUSTOMER="Asha", REFUND_DAILY_CAP="40000") as c:          # a real session: Asha is logged in; the cap is lowered so we can reach it
        T = (await c.list_tools()).tools; print(f"server started and listed in {(time.perf_counter() - t) * 1000:.0f} ms; tools (no sandbox tools outside the sandbox; * = required):")
        for x in T:
            a, req = x.annotations, x.input_schema.get("required", []); kind = "read-only" if a and a.read_only_hint else "DESTRUCTIVE" if a and a.destructive_hint else "writes"
            print(f"  {x.name:13} {kind:11} args: {', '.join(k + ('*' if k in req else '') for k in x.input_schema['properties'])}")
        ms = []
        for _ in range(100): t = time.perf_counter(); await c.call_tool("find_order", {"order": 1042}); ms.append((time.perf_counter() - t) * 1000)
        print(f"\n100 find_order calls: p50 {pct(ms, .5):.2f} ms, p95 {pct(ms, .95):.2f} ms\n\nthe server's own limits, Asha logged in:")
        ok = lambda o, a: f"Priya:{sign(o, a, 'Priya')}"
        for what, args in [("more than the price", {"order": 1042, "amount": 49999}), ("₹32,999, no approval", {"order": 1070, "amount": 32999}), ("approval made up", {"order": 1070, "amount": 32999, "approval": "Priya:0123456789abcdef"}),
                           ("approval signed by the manager", {"order": 1070, "amount": 32999, "approval": ok(1070, 32999)}), ("the same refund again", {"order": 1070, "amount": 32999, "approval": ok(1070, 32999)}),
                           ("Ravi's order", {"order": 1051, "amount": 5999}), ("₹3,499 for the mixer", {"order": 1042, "amount": 3499}), ("₹12,999 more, signed", {"order": 1093, "amount": 12999, "approval": ok(1093, 12999)})]:
            r = await c.call_tool("issue_refund", args | {"reason": "test"}); print(f"  {what:32} → {'refused: ' + r.content[0].text.split(': ', 1)[1] if r.is_error else 'paid ' + r.structured_content['refund']}")
    async with server() as c:
        r = await run_task(c, build_workflow(c), TASKS[16]); print(f"\na tool error inside the graph: {r['customer']}: “{r['task']}”\n  tools: {r['tools']} → decision: {r['decision']}\n  reply: {r['reply']}")
asyncio.run(main())
