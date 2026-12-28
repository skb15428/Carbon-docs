# Purpose: test an MCP server like any other program: a client connects to it in the same process, lists what it offers, calls tools, sends wrong input, and plays the person who says yes or no.
import asyncio
from mcp import Client
from mcp.types import ElicitResult
import mcp_shop
async def main():
    for answer in (False, True):
        async def person(ctx, params): print(f"  [the person is asked: {params.message} → {'yes' if answer else 'no'}]"); return ElicitResult(action="accept", content={"confirm": answer})
        async with Client(mcp_shop.shop, elicitation_callback=person) as c:
            if not answer:
                T = (await c.list_tools()).tools; print("protocol", c.protocol_version, "| tools:", ", ".join(t.name for t in T)); print("schema of refund:", T[2].input_schema["properties"])
                print("resources:", [str(r.uri) for r in (await c.list_resources()).resources], "| prompts:", [p.name for p in (await c.list_prompts()).prompts]); print("rules:", (await c.read_resource("rules://returns")).contents[0].text, "\n")
                for name, args in (("find_order", {"order": 1071}), ("find_order", {"order": 9999}), ("find_order", {"order": 12}), ("cancel", {"order": 1051}), ("cancel", {"order": 1051})): r = await c.call_tool(name, args); print(f"{name}({args['order']}) → {'ERROR ' if r.is_error else ''}{' '.join(r.content[0].text.split())[:150]}")
            r = await c.call_tool("refund", {"order": 1071}); print("refund(1071) →", r.content[0].text)
            if answer: r = await c.call_tool("refund", {"order": 1071}); print("refund(1071) again →", r.content[0].text)
asyncio.run(main())
