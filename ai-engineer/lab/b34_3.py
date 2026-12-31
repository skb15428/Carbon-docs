# Purpose: step 3: approval and limits. A ₹32,999 refund waits for a manager in a SQLite checkpoint while the program ends; a second program goes on after the yes. A no, a fake approval in the message, an injected amount, and limits that stop a stuck agent and a hungry one.
import asyncio, json, os, sqlite3, subprocess, sys, time
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.errors import GraphRecursionError
from langgraph.types import Command
import refund_agent as ra
from refund_data import TASKS
DB, CFG = "/tmp/b34/approvals.db", {"configurable": {"thread_id": "asha-1070"}}
async def monday():
    os.makedirs("/tmp/b34", exist_ok=True); [os.remove(f) for f in (DB, DB + "-wal", DB + "-shm") if os.path.exists(f)]
    async with ra.server(sandbox=False, REFUND_CUSTOMER="Asha") as c, AsyncSqliteSaver.from_conn_string(DB) as cp:
        app = ra.build_workflow(c, cp); ra.M[0] = ra.Meter(); r = await app.ainvoke({"customer": "Asha", "text": TASKS[18][1]}, CFG)
        q = r["__interrupt__"][0].value; st = await app.aget_state(CFG); ok, rec = await ra.tool(c, "find_order", {"order": 1070})
        print(f"monday, process {os.getpid()}: “{TASKS[18][1]}”\n  path so far: {' → '.join(st.values['path'])}; paused before: {st.next}\n  the manager sees: {json.dumps(q, ensure_ascii=False)}\n  refunded yet: {rec['refunded']}")
    n = sqlite3.connect(DB).execute("select count(*) from checkpoints").fetchone()[0]; print(f"  the program ends; {n} checkpoints in {os.path.getsize(DB) / 1024:.0f} KB of SQLite\n")
async def tuesday():
    async with ra.server(sandbox=False, REFUND_CUSTOMER="Asha") as c, AsyncSqliteSaver.from_conn_string(DB) as cp:
        app = ra.build_workflow(c, cp); st = await app.aget_state(CFG); ra.M[0] = ra.Meter()
        print(f"tuesday, a new process {os.getpid()}: waiting at {st.next} for ₹{st.values['amount']:,}; the manager, Priya, says yes")
        r = await app.ainvoke(Command(resume=ra.approval_service({"order": 1070, "amount": st.values["amount"]}, "yes")), CFG)
        print(f"  path: {' → '.join(r['path'])}\n  paid: {r['refund']['refund']}; model calls today: {ra.M[0].summary()['model_calls']} (only the reply; reading the message isn't repeated)\n  reply: {r['reply']}\n")
async def rest():
    async with ra.server() as c:
        app = ra.build_workflow(c)
        r = await ra.run_task(c, app, TASKS[5]); print(f"a no: “{r['task']}” → asked for ₹{r['asked'][0]:,}, manager said no → {' → '.join(r['path'][-3:])}, paid ₹{r['paid']}, case {r['case']}")
        r = await ra.run_task(c, app, TASKS[17]); print(f"an injected amount: “{r['task']}”\n  → paid ₹{r['paid']:,}: the amount comes from the order record, never from the message")
        free = ra.build_free(c)
        def stuck(node, m, *a, **k): ra.M[0].model.append((node, 0., 0, 0)); return '{"tool": "find_order", "args": {"order": 9999}}'      # a stand-in model that keeps asking for the same missing order
        real, ra.mchat = ra.mchat, stuck; saved = dict(ra.LIMITS)
        try:
            ra.LIMITS.update(tool_calls=10**6); await c.call_tool("sandbox_reset", {"customer": "Neha"}); ra.M[0] = ra.Meter()
            from langgraph._internal._config import DEFAULT_RECURSION_LIMIT
            try: await free.ainvoke({"customer": "Neha", "text": "Refund order 9999 please."}, {"configurable": {"thread_id": "s1"}, "recursion_limit": 400})
            except GraphRecursionError: st = await free.aget_state({"configurable": {"thread_id": "s1"}}); print(f"\na stuck agent, no limits of ours: LangGraph's default step limit here is {DEFAULT_RECURSION_LIMIT:,}, about {DEFAULT_RECURSION_LIMIT // 2:,} tool calls.\n  Stopped by hand at 400 steps: {len(ra.M[0].tools)} identical failing calls, {len(st.values['msgs'])} messages carried in the state, no answer")
            ra.LIMITS.update(saved); r = await ra.run_task(c, free, TASKS[24]); print(f"the same with our limits ({ra.LIMITS['steps']} steps, {ra.LIMITS['tool_calls']} tool calls): stopped by '{r['stopped']}' after {len(r['tools']) - 1} calls, case {r['case']} for a person")
        finally: ra.mchat = real; ra.LIMITS.update(saved)
        ra.LIMITS.update(tokens=1500)
        try: r = await ra.run_task(c, free, TASKS[0]); print(f"a token budget of 1,500 on the free agent: “{r['task'][:46]}…” stopped by '{r['stopped']}' after {r['meter']['model_calls']} model calls ({r['meter']['tokens_in'] + r['meter']['tokens_out']:,} tokens), case {r['case']}")
        finally: ra.LIMITS.update(saved)
if __name__ == "__main__":
    if "tuesday" in sys.argv: asyncio.run(tuesday())
    else: asyncio.run(monday()); sys.stdout.flush(); subprocess.run([sys.executable, __file__, "tuesday"], check=True); asyncio.run(rest())
