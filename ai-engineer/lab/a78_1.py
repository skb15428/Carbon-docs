# Purpose: the same small agent (one tool, one question) built four ways: plain Python, OpenAI Agents SDK, Pydantic AI, LangGraph. All talk to a stand-in model that writes down every request. What do they send, how many lines, how many packages, how long does the import take?
import asyncio, importlib.metadata as md, inspect, json, os, subprocess, sys, urllib.request
os.environ.update(OPENAI_AGENTS_DISABLE_TRACING="1", OPENAI_API_KEY="none", PYDANTIC_AI_NO_BANNER="1", PYDANTIC_AI_NO_VERSION_CHECK="1"); from fakellm import Fake
TASK, SYS = "Where is order 1070?", "You are the service agent of a shop."
def track(order: int) -> str:
    """Where is the parcel of this order?"""
    return "Mumbai hub, arrives 3 July"
def plain(url):
    tool = {"type": "function", "function": {"name": "track", "description": track.__doc__, "parameters": {"type": "object", "properties": {"order": {"type": "integer"}}, "required": ["order"]}}}
    m = [{"role": "system", "content": SYS}, {"role": "user", "content": TASK}]
    for _ in range(5):
        r = json.load(urllib.request.urlopen(urllib.request.Request(url + "/chat/completions", json.dumps({"model": "m", "messages": m, "tools": [tool]}).encode(), {"Content-Type": "application/json"})))["choices"][0]["message"]; m.append(r)
        if not r.get("tool_calls"): return r["content"]
        for c in r["tool_calls"]: m.append({"role": "tool", "tool_call_id": c["id"], "content": track(**json.loads(c["function"]["arguments"]))})
def openai_agents(url):
    from agents import Agent, OpenAIChatCompletionsModel, Runner, function_tool; from openai import AsyncOpenAI
    a = Agent(name="desk", instructions=SYS, tools=[function_tool(track)], model=OpenAIChatCompletionsModel(model="m", openai_client=AsyncOpenAI(base_url=url, api_key="x")))
    return asyncio.run(Runner.run(a, TASK, max_turns=5)).final_output
def pydantic_ai(url):
    from pydantic_ai import Agent; from pydantic_ai.models.openai import OpenAIChatModel; from pydantic_ai.providers.openai import OpenAIProvider
    return Agent(OpenAIChatModel("m", provider=OpenAIProvider(base_url=url, api_key="x")), system_prompt=SYS, tools=[track]).run_sync(TASK).output
def langgraph(url):
    from typing import Annotated, TypedDict; from langgraph.graph import START, StateGraph; import operator; from openai import OpenAI
    class S(TypedDict): messages: Annotated[list, operator.add]
    c = OpenAI(base_url=url, api_key="x"); tool = {"type": "function", "function": {"name": "track", "description": track.__doc__, "parameters": {"type": "object", "properties": {"order": {"type": "integer"}}, "required": ["order"]}}}
    def model(s): return {"messages": [c.chat.completions.create(model="m", messages=s["messages"], tools=[tool]).choices[0].message.model_dump(exclude_none=True)]}
    def tools(s): return {"messages": [{"role": "tool", "tool_call_id": x["id"], "content": track(**json.loads(x["function"]["arguments"]))} for x in s["messages"][-1]["tool_calls"]]}
    g = StateGraph(S); g.add_node("model", model); g.add_node("tools", tools); g.add_edge(START, "model"); g.add_conditional_edges("model", lambda s: "tools" if s["messages"][-1].get("tool_calls") else "__end__", ["tools", "__end__"]); g.add_edge("tools", "model")
    return g.compile().invoke({"messages": [{"role": "system", "content": SYS}, {"role": "user", "content": TASK}]})["messages"][-1]["content"]
def deps(name, seen=None):
    seen = set() if seen is None else seen
    try: R = md.requires(name) or []
    except md.PackageNotFoundError: return seen
    if name.lower() in seen: return seen
    seen.add(name.lower())
    for r in R:
        if "extra ==" not in r: deps(__import__("re").match(r"[\w.-]+", r)[0], seen)
    return seen
def import_time(m): return min(float(subprocess.run([sys.executable, "-c", f"import time; t=time.time(); import {m}; print(time.time()-t)"], capture_output=True, text=True).stdout) for _ in range(2))
print(f"{'':18} answer {'':24} | calls | sent, characters | lines | packages | import")
for f, pkg, mod in ((plain, None, "json"), (openai_agents, "openai-agents", "agents"), (pydantic_ai, "pydantic-ai-slim", "pydantic_ai"), (langgraph, "langgraph", "langgraph.graph")):
    s = Fake([[("track", {"order": 1070})], "It is in Mumbai and arrives on 3 July."]).start(); a = f(s.url); size = [len(json.dumps(b)) for _, b in s.seen]
    print(f"{f.__name__:18} {a[:30]:31} | {len(s.seen):5} | {' + '.join(map(str, size)):16} | {len(inspect.getsource(f).splitlines()):5} | {len(deps(pkg)) if pkg else 0:8} | {import_time(mod):.1f} s"); f.sent = s.seen
print("\nwhat they add to the first request that you didn't write:"); mine = set(plain.sent[0][1])
for f in (openai_agents, pydantic_ai, langgraph): b = f.sent[0][1]; t = b["tools"][0]["function"]; print(f"  {f.__name__:14} fields: {sorted(set(b) - mine) or '–'}; in the tool: {sorted(set(t) - {'name', 'description', 'parameters'}) or '–'}, {sorted(set(t['parameters']) - {'type', 'properties', 'required'}) or '–'}")
