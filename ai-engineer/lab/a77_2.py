# Purpose: remember, stop, ask, go back. A refund with checkpoints in a file: the graph pauses for a person, the program ends, a second program goes on from there the next day. Then back in time: what if the person had said something else?
import os, sqlite3, subprocess, sys, tempfile
from typing import TypedDict
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
FILE = os.path.join(tempfile.gettempdir(), "desk.sqlite")
class State(TypedDict, total=False): order: int; amount: int; ok: bool; result: str
def look(s): print("   [look runs]"); return {"amount": {1071: 1599}[s["order"]]}
def approve(s): print("   [approve starts]"); a = interrupt({"question": f"Pay back {s['amount']} rupees for order {s['order']}?"}); return {"ok": a == "yes"}                            # stops here; when it goes on, this node starts again from its first line
def pay(s): print("   [pay runs]"); return {"result": f"{s['amount']} rupees paid"}
def build(db): g = StateGraph(State); [g.add_node(f.__name__, f) for f in (look, approve, pay)]; g.add_edge(START, "look"); g.add_edge("look", "approve"); g.add_conditional_edges("approve", lambda s: "pay" if s["ok"] else END, ["pay", END]); g.add_edge("pay", END); return g.compile(checkpointer=SqliteSaver(db))
app = build(sqlite3.connect(FILE, check_same_thread=False)); T = {"configurable": {"thread_id": "case-1071"}}
if "monday" in sys.argv:
    r = app.invoke({"order": 1071}, T); print("monday: paused with:", r["__interrupt__"][0].value["question"], "| next:", app.get_state(T).next)
elif "tuesday" in sys.argv:
    print("tuesday, a new process: waiting at", app.get_state(T).next, "with", app.get_state(T).values); print("person says yes →", app.invoke(Command(resume="yes"), T).get("result"))
elif "back" in sys.argv:
    H = list(app.get_state_history(T)); print("saved states:", [(h.metadata["step"], h.next[0] if h.next else "end") for h in H]); before = next(h for h in H if h.next == ("approve",))
    fork = app.update_state(before.config, {"amount": 800}); r = app.invoke(None, fork); print("back before the question, amount changed:", r["__interrupt__"][0].value["question"]); r = app.invoke(Command(resume="no"), app.get_state(T).config); print("this time no → result:", r.get("result", "nothing paid"), "| the first run is still in the history:", any(h.values.get("result") for h in app.get_state_history(T)))
else:
    if os.path.exists(FILE): os.remove(FILE)
    for day in ("monday", "tuesday", "back"): print(subprocess.run([sys.executable, __file__, day], capture_output=True, text=True, env=os.environ).stdout, flush=True)
