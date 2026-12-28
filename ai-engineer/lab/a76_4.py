# Purpose: the exercise. A report takes 20 seconds, but no request should hang that long. The server hands out a number at once (a handle), the work goes on in the background, and the client asks from time to time. Also measures how long the two kinds of connection take.
import asyncio, logging, os, sys, time, uuid
import mcp_shop
from mcp import Client, StdioServerParameters
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
srv = MCPServer("reports"); JOBS = {}; logging.disable(logging.ERROR)          # in real life the jobs are in a database, so that every machine sees them (topic 83)
async def work(job, parts):
    for i in range(parts):
        await asyncio.sleep(.05)                                             # stands for a long piece of work
        if JOBS[job]["state"] == "cancelled": return
        JOBS[job]["done"] = i + 1
    JOBS[job].update(state="finished", result=f"sales report, {parts} parts")
@srv.tool()
async def start_report(month: str) -> dict[str, str | int]:
    """Start the sales report for a month (takes about a minute). Returns a job number at once; ask for it with report_status every few seconds."""
    same = next((j for j, x in JOBS.items() if x["month"] == month and x["state"] != "cancelled"), None)                                                                       # started twice by mistake? Give back the same number
    if not same: same = uuid.uuid4().hex[:12]; JOBS[same] = {"month": month, "state": "running", "done": 0, "of": 8, "result": None}; JOBS[same]["task"] = asyncio.create_task(work(same, 8))
    return {"job": same, "state": JOBS[same]["state"], "ask_again_in_seconds": 5}
@srv.tool()
async def report_status(job: str) -> dict[str, str | int]:
    """State of a report job: running (with progress), finished (with result) or cancelled."""
    if job not in JOBS: raise ToolError("unknown job number. Start the report with start_report")
    return {k: v for k, v in JOBS[job].items() if k != "task" and v is not None}
@srv.tool()
async def cancel_report(job: str) -> str:
    """Stop a running report job."""
    if job in JOBS and JOBS[job]["state"] == "running": JOBS[job]["state"] = "cancelled"
    return JOBS.get(job, {"state": "unknown job"})["state"]
async def main():
    async with Client(srv) as c:
        call = lambda n, **a: c.call_tool(n, a); t = time.perf_counter(); j = (await call("start_report", month="2026-06")).structured_content; print(f"started: state {j['state']}, answered after {(time.perf_counter() - t) * 1000:.0f} ms"); print("started again:", "the same job" if (await call("start_report", month="2026-06")).structured_content["job"] == j["job"] else "a second job!")
        while (s := (await call("report_status", job=j["job"])).structured_content)["state"] == "running": print(f"  {s['done']} of {s['of']} parts"); await asyncio.sleep(.13)
        print("  ", s["state"], "→", s["result"]); k = (await call("start_report", month="2026-07")).structured_content["job"]; print("second one stopped:", (await call("cancel_report", job=k)).content[0].text); print("wrong number:", (await call("report_status", job="abc")).content[0].text)
    t = time.perf_counter()
    async with Client(StdioServerParameters(command=sys.executable, args=[mcp_shop.__file__], env={**os.environ})) as c: await c.list_tools(); a = time.perf_counter() - t; t = time.perf_counter(); [await c.call_tool("find_order", {"order": 1071}) for _ in range(50)]; b = (time.perf_counter() - t) / 50
    print(f"\nlocal server (stdio): start {a:.1f} s, then {b * 1000:.0f} ms per call")
if __name__ == "__main__": asyncio.run(main())
