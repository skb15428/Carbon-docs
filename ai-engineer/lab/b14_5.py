# Purpose: step 5: connecting a real client. What a desktop app or Claude Code needs to start the server, and then a real client that does the same: the small model from B13 as an agent that only knows what the MCP server tells it.
import asyncio, json, os, sys
from mcp import Client, StdioServerParameters
from lab import chat
from shop import Q, right
import b14_1
CONFIG = {"mcpServers": {"kaveri-handbook": {"command": "python3", "args": [os.path.abspath(b14_1.__file__), "serve"], "env": {"LAB_MODELS": "/path/to/models"}}}}
async def agent(c, question, limit=4):
    T = (await c.list_tools()).tools; names = [t.name for t in T]; args = {k: v for t in T for k, v in t.input_schema["properties"].items()} | {"text": {"type": "string"}}
    rules = "You answer customers of the shop Kaveri Home using these tools:\n" + "\n".join(f"- {t.name}({', '.join(t.input_schema['properties'])}): {t.description}" for t in T) + "\n- answer(text): the reply to the customer, one short sentence with the exact numbers\nReply with JSON {\"tool\": name, \"args\": {...}}. Search first, then read a section, then answer."
    m = [{"role": "system", "content": rules}, {"role": "user", "content": question}]; calls = 0
    for _ in range(limit):
        t = chat(m, max_tokens=120, response_format={"type": "json_object", "schema": {"type": "object", "properties": {"tool": {"type": "string", "enum": names + ["answer"]}, "args": {"type": "object", "properties": args}}, "required": ["tool", "args"]}})
        try: d = json.loads(t)
        except ValueError: return t, calls
        if d["tool"] == "answer": return d["args"].get("text", ""), calls
        r = await c.call_tool(d["tool"], {k: v for k, v in d["args"].items() if k in next(x for x in T if x.name == d["tool"]).input_schema["properties"]}); calls += 1
        out = json.dumps(r.structured_content["result"])[:700] if r.structured_content else r.content[0].text[:700]; m += [{"role": "assistant", "content": t}, {"role": "user", "content": f"Result of {d['tool']}: {out}"}]
    return "", calls
async def main():
    print("for a desktop app (claude_desktop_config.json):\n" + json.dumps(CONFIG, indent=1)[:330] + "\n\nfor Claude Code:  claude mcp add kaveri-handbook -- python3 b14_1.py serve\nfor a web service: {\"url\": \"https://handbook.kaveri.example/mcp\"} plus the login from step 3\n")
    G = [x for x in Q if x[3] == "plain"][:10]; ok = n = 0
    async with Client(StdioServerParameters(command=sys.executable, args=[b14_1.__file__, "serve"], env=dict(os.environ))) as c:
        for q, pats, want, _ in G: a, k = await agent(c, q); ok += right(a, pats); n += k; print(f"   {'✓' if right(a, pats) else '✗'} {q[:44]:44} {k} calls  {a[:60]}")
    print(f"\nthe small model as MCP client: {ok} of 10 right, {n / 10:.1f} tool calls each")
asyncio.run(main())
