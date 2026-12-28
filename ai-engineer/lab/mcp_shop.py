# Purpose: a complete MCP server for the invented shop: three tools, a resource, a prompt, and a tool that asks the person before it pays. Runs locally:  python3 mcp_shop.py            or as a web service:  python3 mcp_shop.py http
import logging, os, sys
from typing import Annotated
from pydantic import BaseModel, Field
from mcp.server import MCPServer
from mcp.server.mcpserver import Elicit, Resolve
from mcp.server.caching import CacheHint
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.request_state import RequestStateSecurity
from mcp.types import ToolAnnotations
ORDERS = {1042: ["MX-210", 3499, "shipped"], 1051: ["AF-30", 5999, "processing"], 1071: ["TS-2", 1599, "cancelled"]}; PAID = set()
logging.disable(logging.ERROR)                                                # keeps the example quiet; in real life you want these lines in your log
KEY = os.environ.get("STATE_KEY")                                              # the same secret on every machine, otherwise a question asked by one can't be answered at the other
shop = MCPServer("kaveri-home", instructions="Orders and rules of the shop Kaveri Home. Look an order up before you change it.", cache_hints={"tools/list": CacheHint(ttl_ms=300_000, scope="public")}, request_state_security=RequestStateSecurity(keys=[KEY]) if KEY else None)
Order = Annotated[int, Field(ge=1000, le=9999, description="4-digit order number")]
@shop.tool(annotations=ToolAnnotations(read_only_hint=True))
def find_order(order: Order) -> dict[str, str | int]:
    """Look up one order: item, price in rupees, status."""
    if order not in ORDERS: raise ToolError(f"no order {order}. Ask the customer for the 4-digit number")                          # a ToolError reaches the model word for word; any other exception only as "Error executing tool"
    return dict(zip(("item", "price", "status"), ORDERS[order]))
@shop.tool(annotations=ToolAnnotations(destructive_hint=True, idempotent_hint=True))
def cancel(order: Order) -> str:
    """Cancel an order that is still processing. Doesn't pay money back."""
    if ORDERS[order][2] == "processing": ORDERS[order][2] = "cancelled"; return f"order {order} cancelled"
    return f"order {order} is {ORDERS[order][2]}, nothing changed"
class Yes(BaseModel): confirm: bool
async def ask_person(order: Order) -> Elicit[Yes]: return Elicit(f"Pay back {ORDERS[order][1]} rupees for order {order}?", Yes)           # runs before the tool; the answer comes from the person, not from the model
@shop.tool(annotations=ToolAnnotations(destructive_hint=True, idempotent_hint=True))
def refund(order: Order, yes: Annotated[Yes, Resolve(ask_person)]) -> str:
    """Pay back a cancelled order. The person is asked first."""
    if not yes.confirm: return "the person said no, nothing was paid"
    if ORDERS[order][2] != "cancelled": return f"order {order} is {ORDERS[order][2]}: only cancelled orders can be paid back"
    if order in PAID: return "already paid, nothing done again"
    PAID.add(order); return f"{ORDERS[order][1]} rupees paid back"
@shop.resource("rules://returns")
def returns() -> str: return "Kitchen appliances: 45 days from delivery. Cookware: 30 days."
@shop.prompt()
def complaint(order: str) -> str: return f"Look up order {order}, read the rules for returns, and write a friendly reply of at most 80 words."
if __name__ == "__main__": shop.run("streamable-http", port=8765) if "http" in sys.argv else shop.run()
