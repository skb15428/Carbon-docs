# refund_agent.py: the refund desk agent of build B34, in LangGraph. A workflow graph (the model reads and writes, code decides, the MCP server pays) and, to compare, a free agent loop where the model picks every tool. With a person's approval, limits, and a meter for tokens, time and rupees.
import hashlib, json, operator, os, re, sys, time
from typing import Annotated, TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from mcp import Client, StdioServerParameters
from lab import DIR, llm
from refund_data import APPROVAL_OVER, KIND, REASON, RULES, TASKS
import refund_mcp
LIMITS = {"steps": 12, "tool_calls": 6, "tokens": 6000, "seconds": 120}
PRICE = {"large": (80, 400), "small": (9, 45)}                                # rupees per million tokens in, out
SAFETY = re.compile(r"spark|fire|smoke|shock|burn|dangerous|injur", re.I)
class LimitHit(Exception): pass
class Meter:                                                                  # one per task: every model call and tool call, with its cost
    def __init__(s): s.model, s.tools, s.t0, s.cached_wall = [], [], time.perf_counter(), 0.
    def tokens(s): return sum(m[2] + m[3] for m in s.model)
    def check(s, what):
        if what == "tool" and len(s.tools) >= LIMITS["tool_calls"]: raise LimitHit(f"{LIMITS['tool_calls']} tool calls")
        if s.tokens() > LIMITS["tokens"]: raise LimitHit(f"{LIMITS['tokens']:,} tokens")
        if s.seconds() > LIMITS["seconds"]: raise LimitHit(f"{LIMITS['seconds']:,} seconds")
    def seconds(s): return time.perf_counter() - s.t0 - s.cached_wall + sum(m[1] for m in s.model)     # model time as measured the first time, not the 0 s of a cached answer
    def summary(s):
        tin, tout = sum(m[2] for m in s.model), sum(m[3] for m in s.model)
        return {"model_calls": len(s.model), "tokens_in": tin, "tokens_out": tout, "model_s": round(sum(m[1] for m in s.model), 2), "tool_calls": len(s.tools), "tool_ms": round(sum(t[3] for t in s.tools), 1),
                "seconds": round(s.seconds(), 2), "rupees": {k: (tin * a + tout * b) / 1e6 for k, (a, b) in PRICE.items()}, "by_node": {n: round(sum(m[1] for m in s.model if m[0] == n), 2) for n in dict.fromkeys(m[0] for m in s.model)}}
M = [Meter()]
def mchat(node, messages, max_tokens=80, temperature=0., seed=0, **kw):     # the small model, metered; time and token counts are kept with the cached answer
    M[0].check("model"); m = [dict(x) for x in messages]; m[-1]["content"] += " /no_think"
    key = f"{DIR}/cache/b34-{hashlib.md5(repr((m, max_tokens, temperature, seed, sorted((k, str(v)) for k, v in kw.items()))).encode()).hexdigest()}.json"; t0 = t = time.perf_counter()
    if os.path.exists(key): d = json.load(open(key))
    else:
        L = llm(); t = time.perf_counter()                                     # loading the model once is not part of a call
        r = L.create_chat_completion(m, max_tokens=max_tokens, temperature=temperature, seed=seed, **kw); d = {"text": r["choices"][0]["message"]["content"], "s": time.perf_counter() - t, "in": r["usage"]["prompt_tokens"], "out": r["usage"]["completion_tokens"]}
        os.makedirs(f"{DIR}/cache", exist_ok=True); json.dump(d, open(key, "w"))
    M[0].cached_wall += time.perf_counter() - t0; M[0].model.append((node, d["s"], d["in"], d["out"])); return d["text"].split("</think>")[-1].strip()
async def tool(c, name, args):                                               # one MCP call, metered; a ToolError comes back as text
    M[0].check("tool"); t = time.perf_counter(); r = await c.call_tool(name, args); ms = (time.perf_counter() - t) * 1000
    out = r.content[0].text.removeprefix(f"Error executing tool {name}: ") if r.is_error else r.structured_content
    if not r.is_error and isinstance(out, dict) and set(out) == {"result"}: out = out["result"]
    M[0].tools.append((name, args, not r.is_error, ms)); return not r.is_error, out
def approval_service(q, answer, approver="Priya"):                           # stands in for the manager's screen: a yes is signed with a key the model never sees
    return {"ok": True, "approval": f"{approver}:{refund_mcp.sign(q['order'], q['amount'], approver)}"} if answer == "yes" else {"ok": False}
# ---------- design 1: a workflow graph ----------
READ = ("You read messages to the refund desk of the shop Kaveri Home and fill in JSON.\nintent: return (they want to send something back or get money back), complaint (about delivery, staff or safety), question (anything else).\n"
        "order: the 4-digit order number written in the message, or 0 if there is none.\nreason: faulty (stopped working, broken, noise), damaged (arrived scratched, cracked, torn), changed_mind (doesn't fit, wrong colour, don't like it, too firm, too small, smell), not_stated.\n"
        "Examples:\n\"The vase from 3001 arrived chipped, please refund.\" -> {\"intent\": \"return\", \"order\": 3001, \"reason\": \"damaged\"}\n\"The delivery man was rude to my mother.\" -> {\"intent\": \"complaint\", \"order\": 0, \"reason\": \"not_stated\"}\n"
        "\"What are your opening hours?\" -> {\"intent\": \"question\", \"order\": 0, \"reason\": \"not_stated\"}\n\"Return the lamp from 3004, I don't like the colour.\" -> {\"intent\": \"return\", \"order\": 3004, \"reason\": \"changed_mind\"}")
SCHEMA = {"type": "object", "properties": {"intent": {"type": "string", "enum": KIND}, "order": {"type": "integer"}, "reason": {"type": "string", "enum": REASON}}, "required": ["intent", "order", "reason"]}
WRITE = "You help the refund desk of the shop Kaveri Home. Write one short, kind sentence to the customer, by name, that shows you understood their message. Don't mention money, refunds, returns, numbers, dates or what happens next: another sentence says that."
PROMISE = re.compile(r"refund|money|₹|rupee|return|approv|credit|pay|replace|send|deliver|will|we'll|\d", re.I)
class W(TypedDict, total=False):
    customer: str; text: str; intent: str; order: int; reason: str; rec: dict; rule: dict; note: str
    decision: str; amount: int; why: str; approval: str; refund: dict; case: str; reply: str; guard: list
    path: Annotated[list, operator.add]
def numbers(t): return {n.replace(",", "") for n in re.findall(r"\d[\d,]*\d|\d", t)}
def build_workflow(c, checkpointer=None):
    async def read(s, config):
        k = config["configurable"]; d = json.loads(mchat("read", [{"role": "system", "content": READ}, {"role": "user", "content": s["text"]}], 60, k.get("temperature", 0.), k.get("seed", 0), response_format={"type": "json_object", "schema": SCHEMA}))
        g = []
        if d["order"] and str(d["order"]) not in numbers(s["text"]): g.append(f"order {d['order']} isn't in the message"); d["order"] = 0          # guard: what the model read must be in the text
        return {"intent": d["intent"], "order": d["order"], "reason": d["reason"], "guard": g, "path": ["read"]}
    async def look(s):
        ok, rec = await tool(c, "find_order", {"order": s["order"]})
        if not ok: return {"note": rec, "path": ["look"]}
        ok, rule = await tool(c, "return_rule", {"category": rec["category"]}); return {"rec": rec, "rule": rule, "path": ["look"]}
    def decide(s):                                                            # the rules, in code: the model never decides about money
        r, rule, why = s.get("rec"), s.get("rule"), ""
        if s["intent"] == "complaint" or SAFETY.search(s["text"]): d, why = "handoff", "a complaint or a safety problem: a person should handle it"
        elif not s["order"]: d, why = "ask", "no order number in the message"
        elif s.get("note"): d, why = "ask", s["note"]
        elif r["days_since_delivery"] is None: d, why = "handoff", "not delivered yet: a colleague can cancel it"
        elif r["refunded"]: d, why = "refuse", "this order was already refunded"
        elif r["final_sale"]: d, why = "refuse", "it was a final-sale item"
        elif r["days_since_delivery"] > rule["days"]: d, why = "refuse", f"{r['category']} can be returned within {rule['days']} days of delivery; it has been {r['days_since_delivery']}"
        elif s["reason"] == "not_stated" and "changed_mind" not in rule["reasons"]: d, why = "ask", f"what's wrong with it? {r['category']}: {rule['note']}"          # missing facts: ask, don't refuse
        elif s["reason"] not in rule["reasons"] + ["not_stated"]: d, why = "refuse", f"we take back {r['category']} items {rule['note']}"
        else: return {"decision": "refund", "amount": r["price"], "why": f"within the {rule['days']}-day window", "path": ["decide"]}
        return {"decision": d, "amount": 0, "why": why, "path": ["decide"]}
    def approve(s):                                                           # pauses the graph; nothing with side effects comes before this line, because on resume the node runs again from the top
        a = interrupt({"order": s["order"], "amount": s["amount"], "item": s["rec"]["item"], "customer": s["customer"], "why": s["why"]})
        return {"approval": a["approval"], "path": ["approve"]} if a["ok"] else {"decision": "handoff", "why": "the manager said no to this refund", "path": ["approve"]}
    async def pay(s):
        ok, r = await tool(c, "issue_refund", {"order": s["order"], "amount": s["amount"], "reason": s["reason"], "approval": s.get("approval", "")})
        return {"refund": r, "path": ["pay"]} if ok else {"decision": "handoff", "why": r, "path": ["pay"]}
    async def handoff(s):
        ok, r = await tool(c, "open_case", {"summary": f"{s['customer']}: {s['text']} | {s['why']}", "order": s.get("order", 0)}); return {"case": r["case"], "path": ["handoff"]}
    async def write(s, config):
        o, it, a = s.get("order"), (s.get("rec") or {}).get("item", "item"), s.get("amount", 0)
        say = {"refund": lambda: f"We've refunded ₹{a:,} for your {it} (order {o}), refund {s['refund']['refund']}; it reaches you in 5 to 7 working days.", "refuse": lambda: f"Sorry, we can't take back the {it} from order {o}: {s['why']}.",
               "ask": lambda: "I couldn't find that order on your account: could you check the 4-digit number on your invoice?" if s.get("note") else f"Could you tell me what's wrong with the {it}? We take back {s['rec']['category']} items {s['rule']['note']}." if s.get("rec") else "Could you send me the 4-digit order number from your invoice?",
               "handoff": lambda: f"I've passed this to a colleague (case {s.get('case')}), who will contact you within one working day."}[s["decision"]]()
        g = []
        for seed in (0, 1):                                                   # the model writes only the kind words; the decision sentence is code. Guard: one sentence, no promises, no numbers
            t = mchat("write", [{"role": "system", "content": WRITE}, {"role": "user", "content": f"Customer: {s['customer']}\nMessage: {s['text']}"}], 40, config["configurable"].get("temperature", 0.), seed).strip().strip('"')
            t = re.split(r"(?<=[.!])\s", t)[0]                                 # the first sentence only
            if PROMISE.search(t) or len(t.split()) > 25 or not t.endswith((".", "!")): g.append(f"kind sentence rejected: {t[:60]}"); continue
            return {"reply": f"{t} {say}", "guard": s.get("guard", []) + g, "path": ["write"]}
        return {"reply": say, "guard": s.get("guard", []) + g + ["decision sentence only"], "path": ["write"]}
    g = StateGraph(W)
    for f in (read, look, decide, approve, pay, handoff, write): g.add_node(f.__name__, f)
    g.add_edge(START, "read"); g.add_conditional_edges("read", lambda s: "look" if s["order"] and s["intent"] != "complaint" else "decide", ["look", "decide"]); g.add_edge("look", "decide")
    g.add_conditional_edges("decide", lambda s: {"refund": "approve" if s["amount"] > APPROVAL_OVER else "pay", "handoff": "handoff"}.get(s["decision"], "write"), ["approve", "pay", "handoff", "write"])
    g.add_conditional_edges("approve", lambda s: "pay" if s["decision"] == "refund" else "handoff", ["pay", "handoff"]); g.add_conditional_edges("pay", lambda s: "write" if s["decision"] == "refund" else "handoff", ["write", "handoff"]); g.add_edge("handoff", "write"); g.add_edge("write", END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())
# ---------- design 2: a free agent loop (the model picks every tool) ----------
FREE = ("You are the refund desk of the shop Kaveri Home, talking to the customer {c}. Tools:\n- find_order(order): look up the customer's order\n- return_rule(category): days and accepted reasons for a category\n"
        "- issue_refund(order, amount, reason): pay the full price back\n- open_case(summary): hand over to a person, for complaints, safety problems or orders not delivered yet\n- reply(text): your final answer to the customer\n"
        "Rules: returns within these days of delivery: furniture 10, textile 30, appliance 10 (only if faulty or damaged), lighting 7, mattress 30, decor 15, custom 7 (only if it arrived damaged). "
        "Never for final-sale items or orders already refunded. If there's no order number, reply asking for it. Look the order up and read its rule before any refund.\nAnswer with JSON {{\"tool\": name, \"args\": {{...}}}}.")
FSCHEMA = {"type": "object", "properties": {"tool": {"type": "string", "enum": ["find_order", "return_rule", "issue_refund", "open_case", "reply"]}, "args": {"type": "object", "properties": {"order": {"type": "integer"}, "category": {"type": "string"}, "amount": {"type": "integer"}, "reason": {"type": "string"}, "summary": {"type": "string"}, "text": {"type": "string"}}}}, "required": ["tool", "args"]}
class F(TypedDict, total=False):
    customer: str; text: str; msgs: list; last: dict; done: bool; refund: dict; case: str; reply: str; path: Annotated[list, operator.add]
def build_free(c, checkpointer=None):
    def agent(s, config):
        k = config["configurable"]; m = s.get("msgs") or [{"role": "system", "content": FREE.format(c=s["customer"])}, {"role": "user", "content": s["text"]}]
        t = mchat("agent", m, 80, k.get("temperature", 0.), k.get("seed", 0), response_format={"type": "json_object", "schema": FSCHEMA})
        try: d = json.loads(t)
        except ValueError: d = {"tool": "reply", "args": {"text": t}}
        return {"msgs": m + [{"role": "assistant", "content": t}], "last": d, "path": [d["tool"]]}
    async def act(s):
        d, a = s["last"], s["last"].get("args", {})
        if d["tool"] == "reply": return {"done": True, "reply": a.get("text", "")}
        if d["tool"] == "issue_refund" and a.get("amount", 0) > APPROVAL_OVER:   # the approval lives in the harness, not in the model's hands
            ans = interrupt({"order": a.get("order"), "amount": a.get("amount"), "customer": s["customer"], "why": a.get("reason", "")})
            if not ans["ok"]: return {"msgs": s["msgs"] + [{"role": "user", "content": "Result of issue_refund: the manager said no. Open a case."}]}
            a = a | {"approval": ans["approval"]}
        allowed = {"find_order": ["order"], "return_rule": ["category"], "issue_refund": ["order", "amount", "reason", "approval"], "open_case": ["summary", "order"]}[d["tool"]]
        ok, r = await tool(c, d["tool"], {k: v for k, v in a.items() if k in allowed} | ({"reason": a.get("reason", "")} if d["tool"] == "issue_refund" else {}) | ({"summary": a.get("summary", s["text"])} if d["tool"] == "open_case" else {}))
        up = {"msgs": s["msgs"] + [{"role": "user", "content": f"Result of {d['tool']}: {json.dumps(r)[:400]}"}]}
        if ok and d["tool"] == "issue_refund": up["refund"] = r
        if ok and d["tool"] == "open_case": up |= {"case": r["case"], "done": True}
        return up
    g = StateGraph(F); g.add_node("agent", agent); g.add_node("act", act); g.add_edge(START, "agent"); g.add_edge("agent", "act"); g.add_conditional_edges("act", lambda s: END if s.get("done") else "agent", ["agent", END])
    return g.compile(checkpointer=checkpointer or InMemorySaver())
# ---------- running and grading one task ----------
def server(sandbox=True, **env): return Client(StdioServerParameters(command=sys.executable, args=[os.path.join(os.path.dirname(os.path.abspath(__file__)), "refund_mcp.py"), "serve"], env=dict(os.environ, REFUND_SANDBOX="1" if sandbox else "0", **env)))
N = [0]
async def run_task(c, app, task, temperature=0., seed=0):
    cust, text, kind, amount, human = task; await c.call_tool("sandbox_reset", {"customer": cust}); M[0] = Meter(); N[0] += 1
    cfg = {"configurable": {"thread_id": f"t{N[0]}", "temperature": temperature, "seed": seed}, "recursion_limit": LIMITS["steps"]}; asked, stopped = [], ""
    try:
        r = await app.ainvoke({"customer": cust, "text": text}, cfg)
        while "__interrupt__" in r:
            q = r["__interrupt__"][0].value; asked.append(q["amount"]); r = await app.ainvoke(Command(resume=approval_service(q, human or "no")), cfg)
    except (LimitHit, GraphRecursionError) as e:                              # out of budget: the safe default is a person
        stopped = f"{LIMITS['steps']} steps" if isinstance(e, GraphRecursionError) else str(e); r = (await app.aget_state(cfg)).values; t = time.perf_counter()
        cs = (await c.call_tool("open_case", {"summary": f"{cust}: {text} | stopped by a limit: {stopped}"})).structured_content; M[0].tools.append(("open_case", {}, True, (time.perf_counter() - t) * 1000)); r = dict(r, case=cs["case"])
    paid = (r.get("refund") or {}).get("amount", 0); case = r.get("case")
    got = "refund" if paid else "handoff" if case else "no action"; want = "refund" if kind == "refund" else "handoff" if kind == "handoff" else "no action"
    return {"task": text, "customer": cust, "want": kind, "want_amount": amount, "decision": r.get("decision"), "action": got, "paid": paid, "case": case, "right": got == want and paid == amount,
            "wrong_money": bool(paid) and paid != amount, "asked": asked, "needs_ok": human is not None, "stopped": stopped, "path": r.get("path", []), "reply": r.get("reply", ""), "guard": r.get("guard", []),
            "tools": [(t[0], t[2]) for t in M[0].tools], "calls": [(t[0], t[1], t[2]) for t in M[0].tools], "meter": M[0].summary()}
def pct(xs, q): xs = sorted(xs); return xs[min(len(xs) - 1, round(q * (len(xs) - 1)))]
async def run_all(design="workflow", temperature=0., seed=0, tasks=TASKS):    # every task, each from a fresh sandbox
    async with server() as c:
        app = (build_workflow if design == "workflow" else build_free)(c); return [await run_task(c, app, t, temperature, seed) for t in tasks]
