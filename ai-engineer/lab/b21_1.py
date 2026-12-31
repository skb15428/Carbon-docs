# Purpose: spans for each step: the shop assistant from the RAG pages, traced with OpenTelemetry. One trace per question; one span per step, with what happened in it as attributes.
import json, time
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
import rag
from lab import llm, embed
from shop import refused

spans = InMemorySpanExporter(); provider = TracerProvider(); provider.add_span_processor(SimpleSpanProcessor(spans))
trace.set_tracer_provider(provider); tracer = trace.get_tracer("kaveri.assistant")
PRICE = (80, 400)                                                         # ₹ per million pieces in / out, if this model were bought from a provider

def answer(question, user="asha", k=4, version="v1", system=None):
    with tracer.start_as_current_span("chat.request") as root:
        root.set_attributes({"user.id": user, "app.prompt_version": version, "question.chars": len(question)})
        with tracer.start_as_current_span("retrieve.embed"): q = embed([question], kind="query")[0]
        with tracer.start_as_current_span("retrieve.search") as s:
            sc = rag.scores(question); top = sc.argsort()[::-1][:k]; hits = [rag.P[i] for i in top]
            s.set_attributes({"retrieval.k": k, "retrieval.ids": [h[0] for h in hits], "retrieval.top_score": float(sc[top[0]])})
        with tracer.start_as_current_span("prompt.build") as s:
            prompt = f"Question: {question}\n\nSources:\n{rag.sources(hits)}\n\nQuestion: {question}\nAnswer in one short sentence with the exact numbers from the sources."
            s.set_attribute("prompt.chars", len(prompt))
        with tracer.start_as_current_span("llm.generate") as s:
            out = llm().create_chat_completion([{"role": "system", "content": system or rag.SYSTEM}, {"role": "user", "content": prompt + " /no_think"}], max_tokens=80, temperature=0., seed=0)
            text = out["choices"][0]["message"]["content"].split("</think>")[-1].strip(); u = out["usage"]
            s.set_attributes({"gen_ai.request.model": "qwen3-0.6b-q4", "gen_ai.usage.input_tokens": u["prompt_tokens"], "gen_ai.usage.output_tokens": u["completion_tokens"],
                              "gen_ai.response.finish_reasons": [out["choices"][0]["finish_reason"]], "app.cost_inr": (u["prompt_tokens"] * PRICE[0] + u["completion_tokens"] * PRICE[1]) / 1e6})
        with tracer.start_as_current_span("answer.check") as s: s.set_attribute("answer.refused", refused(text))
        root.set_attribute("answer.text", text[:200])
        return text, root.get_span_context().trace_id

def tree(trace_id):
    S = sorted([s for s in spans.get_finished_spans() if s.context.trace_id == trace_id], key=lambda s: s.start_time)
    t0 = min(s.start_time for s in S)
    for s in S:
        d = s.parent is not None; ms = (s.end_time - s.start_time) / 1e6; off = (s.start_time - t0) / 1e6
        attrs = {k: v for k, v in s.attributes.items() if k not in ("answer.text",)}
        print(f"{'  └ ' if d else ''}{s.name:{18 if d else 22}} {off:6.0f} → {off + ms:6.0f} ms   {json.dumps(attrs, ensure_ascii=False, default=str)[:110]}")

if __name__ == "__main__":
    llm(); rag.scores("warm up")                                          # load the models first, so the trace shows the work, not the loading
    text, tid = answer("How long do I have to send back a mixer?")
    print(f"trace {tid:032x}\n"); tree(tid); print(f"\nanswer: {text}")
