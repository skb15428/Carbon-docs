# Purpose: the service desk as a graph: nodes that do something, edges that say what comes next, one shared state. Two nodes work side by side, and a reducer decides how their results are merged. With and without the reducer.
import operator, time
from typing import Annotated, TypedDict
from langgraph.graph import END, START, StateGraph
class State(TypedDict, total=False):
    task: str; order: int; status: str; parcel: str; reply: str
    log: Annotated[list, operator.add]                                       # reducer: new entries are appended instead of replacing the old ones
def read(s): return {"order": int(next(w for w in s["task"].split() if w.strip("?.").isdigit()).strip("?.")), "log": ["read"]}
def look_order(s): time.sleep(.3); return {"status": {1070: "shipped", 1051: "processing"}.get(s["order"], "unknown"), "log": ["look_order"]}
def look_parcel(s): time.sleep(.3); return {"parcel": {1070: "Mumbai hub"}.get(s["order"], "none"), "log": ["look_parcel"]}
def answer(s): return {"reply": f"Order {s['order']} is {s['status']}, parcel: {s['parcel']}.", "log": ["answer"]}
def person(s): return {"reply": "A colleague will call you.", "log": ["person"]}
def route(s): return "person" if s["status"] == "unknown" else "answer"       # a conditional edge: an ordinary function decides
g = StateGraph(State); [g.add_node(f.__name__, f) for f in (read, look_order, look_parcel, answer, person)]; g.add_node("join", lambda s: {})
g.add_edge(START, "read"); g.add_edge("read", "look_order"); g.add_edge("read", "look_parcel"); g.add_edge(["look_order", "look_parcel"], "join"); g.add_conditional_edges("join", route, ["answer", "person"]); g.add_edge("answer", END); g.add_edge("person", END); app = g.compile()
if __name__ == "__main__":
    for t in ("Where is order 1070?", "Where is order 9999?"): a = time.time(); r = app.invoke({"task": t}); print(f"{t} → {r['reply']}\n   {' → '.join(r['log'])}   ({time.time() - a:.1f} s, two lookups of 0.3 s side by side)")
    class Bad(TypedDict, total=False): found: list                           # the same key written by two nodes at once, without a reducer
    b = StateGraph(Bad); b.add_node("a", lambda s: {"found": ["a"]}); b.add_node("b", lambda s: {"found": ["b"]}); b.add_edge(START, "a"); b.add_edge(START, "b"); b.add_edge("a", END); b.add_edge("b", END)
    try: b.compile().invoke({})
    except Exception as e: print(f"\nwithout a reducer: {type(e).__name__}: {str(e).splitlines()[0][:110]}")
    print("\nthe graph:", ", ".join(f"{e.source}→{e.target}{' ?' if e.conditional else ''}" for e in app.get_graph().edges))
