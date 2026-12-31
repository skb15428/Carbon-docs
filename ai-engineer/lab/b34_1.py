# Purpose: step 1: the job and its graph. A refund desk in LangGraph: the model reads the message and writes one kind sentence, code decides by the rules, the MCP server looks things up and pays, a person approves big refunds. Four customer messages go through it.
import asyncio
from refund_agent import build_workflow, run_task, server
from refund_data import TASKS
KIND = {"read": "model", "look": "MCP: find_order, return_rule", "decide": "code: the rules", "approve": "a person, above ₹10,000", "pay": "MCP: issue_refund", "handoff": "MCP: open_case", "write": "code sentence + model's kind words"}
async def main():
    async with server() as c:
        app = build_workflow(c); G = app.get_graph()
        print("nodes:"); [print(f"  {n:8} {KIND[n]}") for n in KIND]
        print("edges:", ", ".join(f"{e.source}→{e.target}{'?' if e.conditional else ''}" for e in G.edges if e.source != "__start__" and e.target != "__end__"), "  (? = chosen by a function of the state)\n")
        for i in (2, 4, 15, 19):
            r = await run_task(c, app, TASKS[i]); m = r["meter"]; what = r["decision"] + (f", paid ₹{r['paid']:,}" if r["paid"] else "") + (f", case {r['case']}" if r["case"] else "")
            print(f"{r['customer']}: “{r['task']}”\n  path: {' → '.join(r['path'])}\n  decision: {what}   ({m['model_calls']} model calls, {m['tool_calls']} tool call{'s' if m['tool_calls'] != 1 else ''}, {m['tokens_in']} tokens in, {m['tokens_out']} out, {m['seconds']} s)\n  reply: {r['reply']}\n")
asyncio.run(main())
