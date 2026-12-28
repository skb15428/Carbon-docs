# Purpose: the exercise. Turns an ordinary Python function into a tool: name, description and schema come from the function itself, the input is checked before it runs, and an error says to the model what to do instead.
import inspect, json
from typing import Literal, get_type_hints
from pydantic import Field, TypeAdapter, ValidationError, create_model
from typing import Annotated
REG = {}
def tool(f):                                                                  # decorator: reads name, docstring, types and defaults
    hints = get_type_hints(f, include_extras=True); sig = inspect.signature(f); fields = {n: (hints[n], ... if p.default is inspect._empty else p.default) for n, p in sig.parameters.items()}
    M = create_model(f.__name__, __config__={"extra": "forbid"}, **fields); s = M.model_json_schema(); s.pop("title", None); [p.pop("title", None) for p in s["properties"].values()]
    REG[f.__name__] = (f, M, {"name": f.__name__, "description": inspect.getdoc(f), "input_schema": s}); return f
def call(name, text):                                                         # what the model wrote: a name and JSON as text. Never raises, always answers with something the model can use
    if name not in REG: return f"error: there is no tool {name}. There are: {', '.join(REG)}."
    f, M, d = REG[name]
    try: args = M.model_validate_json(text)
    except ValidationError as e: return "error: " + "; ".join(f"{'.'.join(map(str, x['loc'])) or 'input'}: {x['msg'].lower()} (you sent {json.dumps(x['input'], default=str)[:60]})" for x in e.errors()) + ". Nothing was done. Correct the input and call again."
    try: return f(**{k: getattr(args, k) for k in M.model_fields})
    except Exception as e: return f"error: {e}. Nothing was done."
@tool
def refund(order: Annotated[int, Field(ge=1000, le=9999, description="4-digit order number")], amount: Annotated[int, Field(gt=0, le=20000, description="whole rupees")], reason: Literal["cancelled", "damaged", "goodwill"] = "cancelled") -> str:
    """Pay money back to the customer. Only for orders that are cancelled or were damaged. Don't use it to answer questions about refunds."""
    if order == 1042: raise ValueError("order 1042 is shipped. Use cancel first, or tell the customer that it can't be cancelled any more")
    return f"{amount} rupees paid back for order {order} ({reason})"
print(json.dumps(REG["refund"][2], indent=1)[:760]); print()
for name, text in (("refund", '{"order": 1071, "amount": 1599}'), ("refund", '{"order": "1071", "amount": "1,599 rupees"}'), ("refund", '{"order": 71, "amount": 1599, "reason": "angry"}'), ("refund", '{"order": 1042, "amount": 3499}'), ("refund", '{"order": 1071'), ("pay_back", "{}")): print(f"{name}({text})\n   → {call(name, text)}")
