# chatserver.py: a pretend chat backend for the TypeScript builds: POST /api/chat streams server-sent events (token, tool_start, tool_end, done, error) described by Pydantic models, which also give the JSON Schema the frontend is generated from. Options let a test split events across network chunks, make a tool fail, or switch to a "v2" event shape. Used by build B31.
import asyncio, json, re, sys
from typing import Annotated, Literal, Union
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter
class E(BaseModel): model_config = ConfigDict(json_schema_serialization_defaults_required=True)   # "type" always present in what we send
class Token(E): type: Literal["token"] = "token"; text: str
class ToolStart(E): type: Literal["tool_start"] = "tool_start"; id: str; name: str; args: dict[str, str]
class ToolEnd(E): type: Literal["tool_end"] = "tool_end"; id: str; ok: bool; result: str
class Usage(E): input: int; output: int
class Done(E): type: Literal["done"] = "done"; usage: Usage
class Error(E): type: Literal["error"] = "error"; message: str
Event = Annotated[Union[Token, ToolStart, ToolEnd, Done, Error], Field(discriminator="type")]
def schema(mode="serialization") -> dict: return TypeAdapter(Event).json_schema(mode=mode)
def events(message: str, fail_tool=False):
    out = []
    m = re.search(r"KH-\d{4}-\d{5}", message)
    if m:
        out.append(ToolStart(id="t1", name="track_order", args={"order_id": m.group()}))
        out.append(ToolEnd(id="t1", ok=not fail_tool, result="courier timed out" if fail_tool else "Out for delivery, arriving by 6 pm today"))
        answer = ("Sorry, I couldn't reach the courier just now. I've asked a person to check and reply within the hour." if fail_tool else
                  f"Good news: order {m.group()} is out for delivery and should reach you by 6 pm today, delivery fee ₹0. You’ll get an SMS when the driver is close.")
    else: answer = "Happy to help! Could you share your order number, like KH-2026-12345, so I can check it for you?"
    words = re.findall(r"\S+\s*", answer)
    out += [Token(text=w) for w in words] + [Done(usage=Usage(input=len(message.split()) + 40, output=len(words)))]
    return out
def sse(e: BaseModel, version=1) -> str:
    d = e.model_dump()
    if version == 2 and d["type"] == "token": d["delta"] = d.pop("text")             # a backend change the frontend wasn't told about
    return f"data: {json.dumps(d)}\n\n"
def app():
    from starlette.applications import Starlette
    from starlette.responses import StreamingResponse
    from starlette.routing import Route
    async def chat(req):
        b = await req.json(); chunk, ms = b.get("chunk", 0), b.get("token_ms", 15)
        async def gen():
            for e in events(b.get("message", ""), b.get("fail_tool", False)):
                await asyncio.sleep((.25 if e.type == "tool_end" else ms / 1000))
                text = sse(e, b.get("version", 1)).encode()
                if not chunk: yield text
                else:
                    for i in range(0, len(text), chunk): yield text[i:i + chunk]; await asyncio.sleep(.001)   # events split across network chunks
        return StreamingResponse(gen(), media_type="text/event-stream", headers={"Access-Control-Allow-Origin": "*"})
    return Starlette(routes=[Route("/api/chat", chat, methods=["POST"])])
if __name__ == "__main__":
    if sys.argv[1] == "schema": print(json.dumps(schema(), indent=1)); sys.exit()
    import uvicorn; uvicorn.run(app(), host="127.0.0.1", port=int(sys.argv[1]), log_level="error")
