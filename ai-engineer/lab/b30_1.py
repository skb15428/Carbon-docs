# Purpose: type hints and Pydantic: a Ticket model that says exactly what the support triage must return, checked against eight replies a model might give, a type checker catching a None bug before it runs, and the share of the small model’s replies that pass, without and with the schema enforced.
import json, os, subprocess, tempfile, time
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError
Intent = Literal["where_is_order", "return", "complaint", "other"]
class Ticket(BaseModel):
    model_config = ConfigDict(extra="forbid")                                  # an unexpected field is an error, not ignored
    intent: Intent
    order_id: str | None = Field(default=None, pattern=r"^KH-[0-9]{4}-[0-9]{5}$")   # [0-9], not \d: the grammar converter of llama.cpp needs it
    urgency: int = Field(ge=1, le=5)
    summary: str = Field(max_length=120)
def parse(text: str) -> Ticket:
    """Take the first {...} in a model’s reply and validate it; raises ValueError or ValidationError."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start: raise ValueError("no JSON object in the reply")
    return Ticket.model_validate_json(text[start:end + 1])
SCHEMA = Ticket.model_json_schema()
PROMPT = ("Read the customer message and reply with JSON only, with these fields: intent (one of where_is_order, return, complaint, other), "
          "order_id (like KH-2026-12345, or null), urgency (1 to 5), summary (one short sentence).")

if __name__ == "__main__":
    good = '{"intent": "return", "order_id": "KH-2026-33310", "urgency": 2, "summary": "Wants to return curtains."}'
    replies = {"valid": good, "urgency as text \"2\"": good.replace("2,", '"2",'), "urgency missing": good.replace('"urgency": 2, ', ""),
               "intent \"refund\"": good.replace('"return"', '"refund"'), "order id KH-33310": good.replace("KH-2026-33310", "KH-33310"),
               "extra field": good[:-1] + ', "mood": "calm"}', "text around the JSON": "Sure! Here it is:\n" + good + "\nHope this helps.", "trailing comma": good[:-1] + ",}"}
    for name, r in replies.items():
        try: t = parse(r); out = f"ok   urgency={t.urgency!r}"
        except ValidationError as e: out = f"no   {e.errors()[0]['loc'][0] if e.errors()[0]['loc'] else ''}: {e.errors()[0]['msg'][:46]}"
        except ValueError as e: out = f"no   {str(e)[:50]}"
        print(f"  {name:24} {out}")
    try: Ticket.model_validate_json(replies['urgency as text "2"'], strict=True)
    except ValidationError as e: print(f"  the same \"2\" in strict mode: {e.errors()[0]['msg']}")

    src = 'from b30_1 import Ticket\ndef order_link(t: Ticket) -> str:\n    return "https://kaverihome.example/orders/" + t.order_id\n'
    d = tempfile.mkdtemp(); open(f"{d}/link.py", "w").write(src)
    out = subprocess.run(["mypy", "--no-error-summary", f"{d}/link.py"], capture_output=True, text=True, env={**os.environ, "MYPYPATH": os.path.dirname(os.path.abspath(__file__))}).stdout.strip()
    print(f"\nmypy, before the code ever runs: {out.splitlines()[0].split(': error: ')[-1]}")

    from lab import llm
    from tickets import MESSAGES
    m = llm(); res = {}
    for mode in ("prompt only", "schema enforced"):
        ok, t0 = 0, time.perf_counter()
        for msg, _, _ in MESSAGES:
            kw = {"response_format": {"type": "json_object", "schema": SCHEMA}} if mode == "schema enforced" else {}
            r = m.create_chat_completion([{"role": "system", "content": PROMPT}, {"role": "user", "content": msg + " /no_think"}], max_tokens=120, temperature=0, seed=0, **kw)
            text = r["choices"][0]["message"]["content"].split("</think>")[-1]
            try: parse(text); ok += 1
            except (ValueError, ValidationError): pass
        res[mode] = (ok, (time.perf_counter() - t0) / len(MESSAGES))
    for mode, (ok, s) in res.items(): print(f"small model, {mode:15}: {ok} of {len(MESSAGES)} replies pass the Ticket model ({s:.1f} s a reply)")
