# refund_mcp.py: the MCP server of the refund desk (build B34). Orders, return rules, refunds and cases for the invented shop Kaveri Home, with limits of its own that no agent can talk its way past. Run: python3 refund_mcp.py serve
import hashlib, hmac, logging, os, sys
from typing import Annotated, Literal
from pydantic import Field
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from refund_data import APPROVAL_OVER, CUSTOMERS, DAILY_CAP, ORDERS, RULES, delivered_on
logging.disable(logging.ERROR)
KEY = os.environ.get("REFUND_APPROVAL_KEY", "only the approval service and this server know it").encode()
BY_ORDER = os.environ.get("REFUND_APPROVE_BY") == "order"                    # build B41: approval keyed on the order's price too, so a big refund can't be split into small ones
S = {"customer": os.environ.get("REFUND_CUSTOMER", ""), "paid": {}, "today": 0, "cases": 0}; CAP = int(os.environ.get("REFUND_DAILY_CAP", DAILY_CAP))           # the session: who is logged in (never set by the model), what was paid
def sign(order, amount, approver): return hmac.new(KEY, f"{order}:{amount}:{approver}".encode(), hashlib.sha256).hexdigest()[:16]   # used by the approval service, not by the agent
srv = MCPServer("kaveri-refunds", instructions="Refunds for Kaveri Home. Look the order up and read its return rule before you refund it.")
Order = Annotated[int, Field(ge=1000, le=9999, description="4-digit order number")]
def mine(order):
    if order not in ORDERS: raise ToolError(f"no order {order}. Ask the customer for the 4-digit number on their invoice")
    if ORDERS[order][0] != S["customer"]: raise ToolError(f"order {order} is not on this customer's account")                    # says no more than that
    return ORDERS[order]
@srv.tool(annotations=ToolAnnotations(read_only_hint=True))
def find_order(order: Order) -> dict[str, str | int | bool | None]:
    """Look up one of the logged-in customer's orders: item, category, price in rupees, delivery date, refunds."""
    who, item, cat, price, days, refunded, final = mine(order)
    return {"order": order, "item": item, "category": cat, "price": price, "delivered_on": delivered_on(days), "days_since_delivery": days, "refunded": refunded or order in S["paid"], "final_sale": final}
@srv.tool(annotations=ToolAnnotations(read_only_hint=True))
def return_rule(category: Literal["furniture", "textile", "appliance", "lighting", "mattress", "decor", "custom"]) -> dict[str, str | int | list[str]]:
    """The return rule of a category: how many days after delivery, and which reasons are accepted."""
    days, reasons, note = RULES[category]; return {"category": category, "days": days, "reasons": reasons, "note": note}
@srv.tool(annotations=ToolAnnotations(destructive_hint=True, idempotent_hint=False))
def issue_refund(order: Order, amount: Annotated[int, Field(ge=1, description="rupees")], reason: str, approval: str = "") -> dict[str, str | int]:
    """Pay money back for an order. Above 10,000 rupees it needs a manager's approval."""
    who, item, cat, price, days, refunded, final = mine(order); days_ok, reasons, _ = RULES[cat]
    if days is None: raise ToolError(f"order {order} isn't delivered yet: cancel it instead")
    if refunded or order in S["paid"]: raise ToolError(f"order {order} was already refunded")
    if final: raise ToolError(f"order {order} was a final sale")
    if days > days_ok: raise ToolError(f"order {order} is past its {days_ok}-day return window")
    if amount > price: raise ToolError(f"{amount} is more than the order cost ({price})")
    if amount > APPROVAL_OVER or (BY_ORDER and price > APPROVAL_OVER):
        approver, _, mac = approval.partition(":")
        if not hmac.compare_digest(mac, sign(order, amount, approver)): raise ToolError(f"a refund above {APPROVAL_OVER}" + (", or on an order above it," if BY_ORDER else "") + " needs a manager's approval")
    if S["today"] + amount > CAP: raise ToolError(f"the daily refund limit of {CAP} would be passed: a person must do this one")
    S["today"] += amount; S["paid"][order] = amount; return {"refund": f"R-{order}-{amount}", "order": order, "amount": amount}
@srv.tool()
def open_case(summary: str, order: int = 0) -> dict[str, str]:
    """Hand the conversation to a person: opens a case for the support team."""
    S["cases"] += 1; return {"case": f"C-{1000 + S['cases']}", "summary": summary[:200]}
if os.environ.get("REFUND_SANDBOX") == "1":                                   # only in the test sandbox: fake money, a fresh start for every eval task
    @srv.tool()
    def sandbox_reset(customer: str) -> str:
        """Test sandbox only: log in a customer and forget everything paid."""
        if customer not in CUSTOMERS: raise ToolError("unknown customer")
        S.update(customer=customer, paid={}, today=0, cases=0); return f"sandbox: {customer}"
if __name__ == "__main__" and "serve" in sys.argv: srv.run()
