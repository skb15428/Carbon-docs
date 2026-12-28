# Purpose: how much do names, descriptions and error messages matter? The same tiny model, the same seven tools, the same 24 requests; only the texts around the tools change.
import desk
from desk import TASKS, TOOLS, agent
FULL = dict(TOOLS)
RICH = {"find_order": "look up an order. Input: order number, phone number or name of the customer. Returns number, item, price, status, dates. Use this first if you don't have an order number", "track": "where is a shipped parcel now, and when does it arrive? Input: 4-digit order number", "stock": "how many pieces of a product are left? Input: product code, e.g. MX-210", "handbook": "the shop's rules: returns, delivery, warranty, manuals. Input: a question. Not for single orders",
        "cancel": "cancel an order that is still processing. Input: 4-digit order number. Doesn't pay money back", "refund": "pay the money back. Only for orders that are already cancelled. Input: 4-digit order number", "note": "only for complaints or things no other tool can do: leaves a note for a human colleague. Input: the note"}
def run(name, tools, hints=False, examples=False):
    old = dict(desk.TOOLS); desk.TOOLS.clear(); desk.TOOLS.update(tools); ok, calls, wrong = 0, 0, 0
    for t, _, check in TASKS: a, tr, db = agent(t, tools=tuple(tools), examples=examples, hints=hints); ok += bool(check(db, a)); calls += len(tr) + (a != ""); wrong += sum(o.startswith("error") for *_, o in tr)
    desk.TOOLS.clear(); desk.TOOLS.update(old); print(f"{name:44} {ok:4} of 24 | {calls / 24:9.1f} | {wrong:6}", flush=True)
print(f"{'':44} {'done':10} | calls each | errors")
run("tool_1 … tool_7, no description", {f"tool_{i}": (f, "a tool") for i, (f, _) in enumerate(FULL.values(), 1)})
run("tool_1 … tool_7, with a description", {f"tool_{i}": f for i, f in enumerate(FULL.values(), 1)})
run("good names, no description", {n: (f, "") for n, (f, _) in FULL.items()})
run("good names, short description", FULL)
run("good names, long: what, when, when not", RICH_T := {n: (f, RICH[n]) for n, (f, _) in FULL.items()})
run("… + errors that say what to do", RICH_T, hints=True)
run("… + two examples", RICH_T, hints=True, examples=True)
