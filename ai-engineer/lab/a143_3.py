# Purpose: the common language: OpenTelemetry with the names for AI (gen_ai.…). A real call with the official library, and what comes out at the other end. Whoever writes it this way can change the display program without touching the app. pip install opentelemetry-sdk
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
box = InMemorySpanExporter(); prov = TracerProvider(resource=Resource({"service.name": "service-desk"})); prov.add_span_processor(SimpleSpanProcessor(box)); trace.set_tracer_provider(prov); T = trace.get_tracer("shop")
def agent():
    with T.start_as_current_span("invoke_agent service-desk", attributes={"gen_ai.operation.name": "invoke_agent", "gen_ai.agent.name": "service-desk", "gen_ai.conversation.id": "c-91"}):
        with T.start_as_current_span("chat large-1", attributes={"gen_ai.operation.name": "chat", "gen_ai.provider.name": "example", "gen_ai.request.model": "large-1", "gen_ai.request.temperature": 0.}) as s: s.set_attributes({"gen_ai.response.model": "large-1-2026-10-02", "gen_ai.usage.input_tokens": 1840, "gen_ai.usage.output_tokens": 61, "gen_ai.response.finish_reasons": ["tool_calls"]})
        with T.start_as_current_span("execute_tool find_order", attributes={"gen_ai.operation.name": "execute_tool", "gen_ai.tool.name": "find_order"}) as s:
            try: raise TimeoutError("orders: no answer after 2 s")
            except TimeoutError as e: s.record_exception(e); s.set_status(trace.StatusCode.ERROR, str(e)); s.set_attribute("error.type", "TimeoutError")
NAMES = {"prompt_version": "own name, e.g. app.prompt.version", "input_tokens": "gen_ai.usage.input_tokens", "model": "gen_ai.request.model", "session": "gen_ai.conversation.id", "tool": "gen_ai.tool.name"}
if __name__ == "__main__":
    agent(); S = sorted(box.get_finished_spans(), key=lambda s: s.start_time); ids = {s.context.span_id: s.name for s in S}
    for s in S: print(f"{s.name}   (belongs to: {ids.get(s.parent.span_id) if s.parent else '–'}, {s.status.status_code.name})"); [print(f"     {k:34} {v}") for k, v in s.attributes.items()]
    print("\nour own names → the common ones:"); [print(f"     {a:16} → {b}") for a, b in NAMES.items()]; print("\nin December 2026 all the gen_ai names are still marked “Development”: put them in ONE place of your code, then a change costs a minute")
