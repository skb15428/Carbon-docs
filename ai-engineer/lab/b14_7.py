# Purpose: solution to the exercise: the table of contents as pages (a cursor instead of 84 lines at once), and every section as its own address, handbook://section/{id}, so that a client can show or attach one directly.
import asyncio, base64, urllib.parse
from mcp import Client
from mcp.server.mcpserver.exceptions import ToolError
import b14_1
hb = b14_1.hb
@hb.tool()
def list_sections(cursor: str = "", size: int = 20) -> dict[str, list[str] | str]:
    """Page through the table of contents. Pass the cursor from the last page to get the next one."""
    ids = [p[0] for i, p in enumerate(b14_1.lib().parts) if b14_1.visible(i)]
    try: start = int(base64.urlsafe_b64decode(cursor.encode()).decode()) if cursor else 0
    except Exception: raise ToolError("that cursor isn't one of mine: start again without one")
    page = ids[start:start + size]; nxt = start + size; return {"sections": page, "next": base64.urlsafe_b64encode(str(nxt).encode()).decode() if nxt < len(ids) else ""}          # an opaque cursor: the client mustn't build its own
@hb.resource("handbook://section/{id}")
def section(id: str) -> str: return b14_1.read_section(urllib.parse.unquote(id))
async def main():
    async with Client(hb) as c:
        seen, cur, pages = [], "", 0
        while True:
            r = (await c.call_tool("list_sections", {"cursor": cur, "size": 30})).structured_content; seen += r["sections"]; pages += 1; cur = r["next"]
            if not cur: break
        assert len(seen) == len(set(seen)) == 84; print(f"84 sections in {pages} pages, none twice")
        t = (await c.list_resource_templates()).resource_templates; print("templates:", [x.uri_template for x in t]); u = "handbook://section/" + urllib.parse.quote("refunds#When the money arrives", safe=""); print(u, "→", (await c.read_resource(u)).contents[0].text[:60], "…")
        r = await c.call_tool("list_sections", {"cursor": "made-up"}); assert r.is_error; print("a made-up cursor →", r.content[0].text[-55:]); print("everything right")
asyncio.run(main())
