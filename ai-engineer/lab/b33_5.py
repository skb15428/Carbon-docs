# Purpose: deployed with tracing: the RAG system behind a FastAPI service, every request traced with OpenTelemetry (a span for the gate, BM25, dense search, rerank and generation, with token counts). Fifteen real requests, then the trace data answers the questions you’d ask in production: where does the time go, what does a refused request look like, what does a bad request get.
import random, statistics, threading, time
import httpx, uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, Field
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
import sdrag
from lab import llm
spans = InMemorySpanExporter(); provider = TracerProvider(); provider.add_span_processor(SimpleSpanProcessor(spans)); trace.set_tracer_provider(provider)
tracer = trace.get_tracer("carbon-rag"); GATE = 0.0
class Ask(BaseModel): question: str = Field(min_length=3, max_length=500)
app = FastAPI()
@app.get("/health")
def health(): return {"ok": True, "chunks": len(sdrag.CH)}
@app.post("/ask")
def ask(body: Ask):
    with tracer.start_as_current_span("ask") as root:
        root.set_attribute("question.chars", len(body.question)); t = {}
        hits = sdrag.search(body.question, timings=t, fresh=True)   # no caches: a live service
        start = time.time_ns() - int(sum(t.values()) * 1e6)
        for name in ("bm25", "dense", "rerank"):                                 # the three search stages as child spans, end to end
            s = tracer.start_span(name, start_time=start); start += int(t[name] * 1e6); s.end(end_time=start)
        with tracer.start_as_current_span("gate") as g:
            g.set_attribute("top_score", hits[0][1])
            if hits[0][1] <= GATE: root.set_attribute("refused", True); return {"answer": "I can’t find that in the notes.", "citations": [], "trace_id": f"{root.get_span_context().trace_id:032x}"}
        with tracer.start_as_current_span("generate") as gen:
            notes = "\n\n".join(f"[{n + 1}] {sdrag.DOCS[i]}" for n, (i, _) in enumerate(hits))
            r = llm().create_chat_completion([{"role": "system", "content": sdrag.SYSTEM}, {"role": "user", "content": f"Notes:\n{notes}\n\nQuestion: {body.question} /no_think"}], max_tokens=160, temperature=0)
            gen.set_attribute("tokens.in", r["usage"]["prompt_tokens"]); gen.set_attribute("tokens.out", r["usage"]["completion_tokens"])
            text = r["choices"][0]["message"]["content"].split("</think>")[-1].strip()
        cites = sorted({n for s in sdrag.sentences(text) for n in sdrag.cited(s) if 1 <= n <= len(hits)})
        return {"answer": text, "citations": [{"n": n, "page": sdrag.CH[hits[n - 1][0]]["page"], "section": sdrag.CH[hits[n - 1][0]]["heading"]} for n in cites], "trace_id": f"{root.get_span_context().trace_id:032x}"}
server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8771, log_level="error")); threading.Thread(target=server.run, daemon=True).start()
while not server.started: time.sleep(.05)
c = httpx.Client(base_url="http://127.0.0.1:8771", timeout=120)
print(f"GET /health → {c.get('/health').json()}")
print(f"POST /ask with an empty question → {c.post('/ask', json={'question': ''}).status_code} (validation, no model call)")
qs = [q["q"] for q in random.Random(0).sample(sdrag.QUESTIONS, 400)[300:312]] + ["Who won the 2023 Cricket World Cup?", "How do I bake sourdough bread?", "What is the capital of Australia?"]
t0 = time.perf_counter(); res = [c.post("/ask", json={"question": q}).json() for q in qs]; wall = time.perf_counter() - t0
print(f"15 requests in {wall:.0f} s; refused by the gate: {sum(not r['citations'] and 'can’t find' in r['answer'] for r in res)}")
by = {}
for s in spans.get_finished_spans(): by.setdefault(s.name, []).append((s.end_time - s.start_time) / 1e6)
p = lambda xs, k: sorted(xs)[min(len(xs) - 1, int(k * len(xs)))]
print(f"\n{'span':9} {'count':>5} {'p50 ms':>8} {'p95 ms':>8} {'share of ask time':>18}")
total = sum(by["ask"])
for name in ("ask", "bm25", "dense", "rerank", "gate", "generate"):
    xs = by.get(name, [0]); print(f"{name:9} {len(by.get(name, [])):5} {p(xs, .5):8,.0f} {p(xs, .95):8,.0f} {sum(xs) / total:18.0%}")
tok = [s.attributes for s in spans.get_finished_spans() if s.name == "generate"]
print(f"tokens per answered request: {statistics.mean(a['tokens.in'] for a in tok):,.0f} in, {statistics.mean(a['tokens.out'] for a in tok):.0f} out")
slow = max((s for s in spans.get_finished_spans() if s.name == "ask"), key=lambda s: s.end_time - s.start_time)
kids = sorted((s for s in spans.get_finished_spans() if s.context.trace_id == slow.context.trace_id and s.name != "ask"), key=lambda s: s.start_time)
print(f"\nthe slowest request, trace {slow.context.trace_id:032x}"[:60] + "…: " + " → ".join(f"{s.name} {(s.end_time - s.start_time) / 1e6:,.0f} ms" for s in kids))
r = res[0]; print(f"a response: citations {[(x['n'], x['page']) for x in r['citations']]}, trace_id {r['trace_id'][:12]}… so a user’s complaint can be found")
server.should_exit = True
