# Purpose: what do larger frameworks send that you didn't write? The same question and the same tool, in LangChain, smolagents, Deep Agents and CrewAI (one role, then two), against the stand-in model. Shows the characters of the first request and the beginning of the hidden text. (Runs in an environment of its own: pip install crewai deepagents langchain-openai smolagents)
import io, json, logging, os, sys, contextlib, warnings
os.environ.update(CREWAI_DISABLE_TELEMETRY="true", CREWAI_TRACING_ENABLED="false", OTEL_SDK_DISABLED="true", OPENAI_API_KEY="none", LANGSMITH_TRACING="false"); warnings.filterwarnings("ignore"); logging.disable(logging.CRITICAL); from fakellm import Fake
TASK, SYS = "Where is order 1070?", "You are the service agent of a shop."; END = "It is in Mumbai and arrives on 3 July."
def track(order: int) -> str:
    """Where is the parcel of this order?

    Args:
        order: the order number
    """
    return "Mumbai hub, arrives 3 July"
def langchain(url): from langchain.agents import create_agent; from langchain_openai import ChatOpenAI; return create_agent(ChatOpenAI(model="m", base_url=url, api_key="x"), [track], system_prompt=SYS).invoke({"messages": [("user", TASK)]})
def deep_agents(url): from deepagents import create_deep_agent; from langchain_openai import ChatOpenAI; return create_deep_agent(model=ChatOpenAI(model="m", base_url=url, api_key="x"), tools=[track], system_prompt=SYS).invoke({"messages": [("user", TASK)]})
def smolagents(url): from smolagents import OpenAIServerModel, ToolCallingAgent, tool; return ToolCallingAgent(tools=[tool(track)], model=OpenAIServerModel("m", api_base=url, api_key="x"), instructions=SYS, verbosity_level=0).run(TASK)
def crew(url, roles=1):
    from crewai import LLM, Agent, Crew, Task; from crewai.tools import tool
    m = LLM(model="openai/m", base_url=url, api_key="x"); a = Agent(role="Service agent", goal="Answer customers", backstory=SYS, tools=[tool("track")(track)], llm=m, verbose=False); T = [Task(description=TASK, expected_output="One sentence", agent=a)]; A = [a]
    if roles == 2: b = Agent(role="Quality manager", goal="Check answers", backstory="You check the answers of the service agent.", llm=m, verbose=False); A.append(b); T.append(Task(description="Check and polish the answer.", expected_output="One sentence", agent=b, context=T[:1]))
    return Crew(agents=A, tasks=T, verbose=False).kickoff()
rows = []
for name, f, script in (("langchain create_agent", langchain, None), ("smolagents", smolagents, [[("track", {"order": 1070})], [("final_answer", {"answer": END})]]), ("deepagents", deep_agents, None), ("crewai, one role", crew, None), ("crewai, two roles", lambda u: crew(u, 2), None)):
    s = Fake(script or [[("track", {"order": 1070})], END]).start()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): f(s.url)
    B = [b for p, b in s.seen if "messages" in b]; first = B[0]; text = " ".join(str(m.get("content")) for m in first["messages"]); rows.append((name, len(B), sum(len(json.dumps(b)) for b in B), len(json.dumps(first)), [t["function"]["name"] for t in first.get("tools", [])], text.replace(SYS, "").replace(TASK, "").strip()))
print(f"{'':24} | calls | characters sent, all | first request | tools in it"); print(f"{'plain Python':24} | {2:5} | {992:20,} | {372:13,} | 1")
for n, c, a, f, t, _ in rows: print(f"{n:24} | {c:5} | {a:20,} | {f:13,} | {len(t)}{': ' + ', '.join(t)[:70] if len(t) > 1 else ''}")
print("\nhidden text in the first request:"); [print(f"  {n:22} “{' '.join(x.split())[:150]}…”  ({len(x):,} characters)") for n, _, _, _, _, x in rows if len(x) > 60]
