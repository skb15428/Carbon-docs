# Purpose: a graph inside a graph, news while it's running, and the price: how long does one step take with and without saving, and how large do the saved states get when the conversation grows?
import os, sqlite3, tempfile, time
from typing import Annotated, TypedDict
import operator
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph
class Inner(TypedDict, total=False): order: int; hits: list; secret_notes: str      # state of the subgraph: only "order" and "hits" have the same names as outside
def search(s): get_stream_writer()("searching the handbook …"); return {"hits": ["returns", "refunds"], "secret_notes": "many intermediate steps"}
def choose(s): get_stream_writer()("two rules found"); return {"hits": s["hits"][:1]}
i = StateGraph(Inner); i.add_node("search", search); i.add_node("choose", choose); i.add_edge(START, "search"); i.add_edge("search", "choose"); i.add_edge("choose", END)
class Outer(TypedDict, total=False): order: int; hits: list; reply: str
o = StateGraph(Outer); o.add_node("research", i.compile()); o.add_node("write", lambda s: {"reply": f"Rule: {s['hits'][0]}"}); o.add_edge(START, "research"); o.add_edge("research", "write"); o.add_edge("write", END); app = o.compile()
print("what the user sees while it runs:")
for ns, mode, x in app.stream({"order": 1071}, stream_mode=["custom", "updates"], subgraphs=True): print(f"  {'inside ' if ns else 'outside'} {mode:8} {x}")
print("in the end outside:", app.invoke({"order": 1071}), "← the notes stayed inside\n")
class S(TypedDict): n: int; messages: Annotated[list, operator.add]
def loop(saver, steps=200, size=400):
    g = StateGraph(S); g.add_node("step", lambda s: {"n": s["n"] + 1, "messages": ["x" * size]}); g.add_edge(START, "step"); g.add_conditional_edges("step", lambda s: "step" if s["n"] < steps else END, ["step", END]); a = g.compile(checkpointer=saver); t = time.perf_counter(); a.invoke({"n": 0, "messages": []}, {"configurable": {"thread_id": "1"}, "recursion_limit": steps + 5}); return (time.perf_counter() - t) / steps * 1000
def plain(steps=200): t = time.perf_counter(); s = {"n": 0, "messages": []}; [s.update(n=s["n"] + 1, messages=s["messages"] + ["x" * 400]) for _ in range(steps)]; return (time.perf_counter() - t) / steps * 1000
f = os.path.join(tempfile.gettempdir(), "size.sqlite"); os.path.exists(f) and os.remove(f); db = sqlite3.connect(f, check_same_thread=False)
print("milliseconds per step (200 steps, the state grows by 400 characters each time):"); print(f"  plain Python      {plain():7.4f}\n  LangGraph         {loop(None):7.2f}\n  + saving (memory) {loop(InMemorySaver()):7.2f}\n  + saving (SQLite) {loop(SqliteSaver(db)):7.2f}   a model call: 1,000 to 5,000"); print(f"saved states: {os.path.getsize(f) / 1e6:.1f} MB for 0.08 MB of conversation, because each of the {db.execute('select count(*) from checkpoints').fetchone()[0]} states contains everything so far")
