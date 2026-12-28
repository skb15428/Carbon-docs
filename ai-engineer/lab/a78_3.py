# Purpose: the exercise. Keep the way out open: prompts, tools and rules belong to you, the framework is only a thin adapter. Three adapters (own loop, OpenAI Agents SDK, Pydantic AI) have to pass the same four tests against the stand-in model.
import asyncio, inspect, json, os, urllib.request
os.environ.update(OPENAI_AGENTS_DISABLE_TRACING="1", PYDANTIC_AI_NO_BANNER="1", PYDANTIC_AI_NO_VERSION_CHECK="1", OPENAI_API_KEY="none"); from fakellm import Fake
# --- yours: knows nothing of any framework ---------------------------------
PROMPT, PAID = "You are the service agent of a shop.", []
def track(order: int) -> str:
    """Where is the parcel of this order?"""
    return {1070: "Mumbai hub"}.get(order, "error: no parcel. Look the order up first.")
def refund(order: int) -> str:
    """Pay back a cancelled order."""
    if order in PAID: return "already paid"
    PAID.append(order); return "paid"
TOOLS = [track, refund]; MAX = 4
# --- adapters: the only place that knows a framework: run(task, url) → text -------
def own_loop(task, url):
    S = [{"type": "function", "function": {"name": f.__name__, "description": f.__doc__, "parameters": {"type": "object", "properties": {p: {"type": "integer"} for p in inspect.signature(f).parameters}, "required": list(inspect.signature(f).parameters)}}} for f in TOOLS]; m = [{"role": "system", "content": PROMPT}, {"role": "user", "content": task}]
    for _ in range(MAX):
        r = json.load(urllib.request.urlopen(urllib.request.Request(url + "/chat/completions", json.dumps({"model": "m", "messages": m, "tools": S}).encode(), {"Content-Type": "application/json"})))["choices"][0]["message"]; m.append(r)
        if not r.get("tool_calls"): return r["content"]
        for c in r["tool_calls"]: f = next((f for f in TOOLS if f.__name__ == c["function"]["name"]), None); m.append({"role": "tool", "tool_call_id": c["id"], "content": f(**json.loads(c["function"]["arguments"])) if f else "error: unknown tool"})
    return "handed over: too many steps"
def openai_sdk(task, url):
    from agents import Agent, MaxTurnsExceeded, OpenAIChatCompletionsModel, Runner, function_tool; from openai import AsyncOpenAI
    try: return asyncio.run(Runner.run(Agent(name="desk", instructions=PROMPT, tools=[function_tool(f) for f in TOOLS], model=OpenAIChatCompletionsModel(model="m", openai_client=AsyncOpenAI(base_url=url, api_key="x"))), task, max_turns=MAX)).final_output
    except MaxTurnsExceeded: return "handed over: too many steps"
def pydantic(task, url):
    from pydantic_ai import Agent, UsageLimits; from pydantic_ai.exceptions import UsageLimitExceeded; from pydantic_ai.models.openai import OpenAIChatModel; from pydantic_ai.providers.openai import OpenAIProvider
    try: return Agent(OpenAIChatModel("m", provider=OpenAIProvider(base_url=url, api_key="x")), system_prompt=PROMPT, tools=TOOLS).run_sync(task, usage_limits=UsageLimits(request_limit=MAX)).output
    except UsageLimitExceeded: return "handed over: too many steps"
# --- the contract: the same tests for every adapter --------------------------
def t_answer(run): return "Mumbai" in run([[("track", {"order": 1070})], "It is in Mumbai."])[0]
def t_two_at_once(run): return run([[("track", {"order": 1070}), ("track", {"order": 1})], "One found."])[1][-1]["messages"][-1]["content"].startswith("error: no parcel")
def t_paid_once(run): PAID.clear(); run([[("refund", {"order": 1071})], [("refund", {"order": 1071})], "Done."]); return PAID == [1071]
def t_stops(run): return "handed over" in run([[("track", {"order": 1070})]])[0]
def runner(adapter):
    def run(script): s = Fake(script).start(); a = adapter("Where is it?", s.url); return a, [b for _, b in s.seen]
    return run
T = [t_answer, t_two_at_once, t_paid_once, t_stops]; print(f"{'adapter':12} | lines | " + " | ".join(t.__name__[2:] for t in T))
for a in (own_loop, openai_sdk, pydantic): print(f"{a.__name__:12} | {len(inspect.getsource(a).splitlines()):5} | " + " | ".join(f"{'ok' if t(runner(a)) else 'FAILS':{len(t.__name__) - 2}}" for t in T))
