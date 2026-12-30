# Purpose: step 1: an MCP server for the shop's handbook: two tools (search, read one section) and one resource (the table of contents). The argument schemas come from the type hints; a client in the same process lists and calls them.
import asyncio, logging, sys
from typing import Annotated
from pydantic import Field
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from b12_1 import Library, load, write_folder
logging.disable(logging.ERROR)
hb = MCPServer("kaveri-handbook", instructions="The handbook of the shop Kaveri Home. Search first, then read the section you need.")
_lib = []
def lib():
    if not _lib: write_folder(); _lib.append(Library(load()))
    return _lib[0]
WHO = {"staff": False}          # who is asking: set from the login (step 3), never by the model
def visible(i): L = lib(); p = L.parts[i]; return L.ok[i] or (WHO["staff"] and "(old version)" not in p[1]["title"])
@hb.tool(annotations=ToolAnnotations(read_only_hint=True))
def search_handbook(question: str, k: Annotated[int, Field(ge=1, le=8, description="how many sections")] = 4) -> list[dict[str, str]]:
    """Find the sections of the shop's handbook that answer a question. Returns id, title and the first words of each."""
    import numpy as np; from lab import embed; L = lib(); s = np.array([float(v @ embed([question], kind="query")[0]) if visible(i) else -9. for i, v in enumerate(L.V)])
    return [{"id": L.parts[i][0], "title": f"{L.parts[i][1]['title']}: {L.parts[i][2]}", "start": L.parts[i][3][:90]} for i in np.argsort(-s)[:k]]
@hb.tool(annotations=ToolAnnotations(read_only_hint=True))
def read_section(id: Annotated[str, Field(description="an id from search_handbook, like returns-2026#Return window")]) -> str:
    """Read one section of the handbook in full."""
    L = lib(); i = next((i for i, p in enumerate(L.parts) if p[0] == id), None)
    if i is None or not visible(i): raise ToolError(f"no section {id!r}. Use search_handbook to get the ids")          # a ToolError reaches the model word for word
    return L.parts[i][3]
@hb.resource("handbook://index", description="all titles and headings a customer can read")
def index() -> str: L = lib(); return "\n".join(f"{p[0]}" for i, p in enumerate(L.parts) if visible(i))
async def demo():
    from mcp import Client
    async with Client(hb) as c:
        T = (await c.list_tools()).tools; print("tools:", ", ".join(t.name for t in T)); print("schema of search_handbook:", T[0].input_schema["properties"])
        ix = (await c.read_resource("handbook://index")).contents[0].text.splitlines(); print(f"resource handbook://index: {len(ix)} sections, e.g. {ix[0]!r}")
        r = await c.call_tool("search_handbook", {"question": "How long can I send a mixer back?", "k": 2}); print("search →", r.structured_content["result"][0]["id"], "|", r.structured_content["result"][1]["id"])
        r = await c.call_tool("read_section", {"id": "returns-2026#Return window"}); print("read →", r.content[0].text[:80], "…")
        for args in ({"id": "returns-2025#Return window"}, {"id": "nonsense"}): r = await c.call_tool("read_section", args); print(f"read {args['id']!r} → error: {r.is_error}, {r.content[0].text[:80]}")
        r = await c.call_tool("search_handbook", {"question": "x", "k": 50}); print("k = 50 →", r.is_error, r.content[0].text[:90])
if __name__ == "__main__":
    if "serve" in sys.argv: hb.run()          # stdio: how desktop apps start it
    elif "http" in sys.argv: hb.run("streamable-http", port=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 8790)
    else: asyncio.run(demo())
