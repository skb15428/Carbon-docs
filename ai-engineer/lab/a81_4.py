# Purpose: two agents of different companies talk to each other by A2A 1.0. The shop's agent finds the courier's agent by its card, gives it a task, asks how far it is, answers a question in between, and gets a result. Written by hand with the standard library; the messages are checked with the official types (pip install a2a-sdk).
import json, threading, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from google.protobuf.json_format import ParseDict
from a2a.types import a2a_pb2 as T
PORT = 8790; TASKS = {}
CARD = {"name": "Courier agent", "description": "Looks for lost parcels and arranges new deliveries.", "version": "1.2.0", "supportedInterfaces": [{"url": f"http://127.0.0.1:{PORT}/a2a", "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}], "capabilities": {"streaming": False},
        "defaultInputModes": ["text/plain"], "defaultOutputModes": ["application/json"], "skills": [{"id": "find-parcel", "name": "Find a parcel", "description": "Traces a parcel by its number and says what happens next.", "tags": ["parcel", "tracing"], "examples": ["Where is KH123456789?"]}]}
def step(task, text):                                                         # the inside of the courier's agent: nobody outside sees it
    if "KH" in text: task["status"] = {"state": "TASK_STATE_INPUT_REQUIRED", "message": msg("ROLE_AGENT", "Found in Nagpur, the label is torn. Deliver to the same address in Nashik, yes or no?")}
    elif "yes" in text.lower(): task["status"] = {"state": "TASK_STATE_COMPLETED"}; task["artifacts"] = [{"artifactId": "1", "name": "result", "parts": [{"data": {"place": "Nagpur", "new_delivery": "2026-07-04"}}]}]
    else: task["status"] = {"state": "TASK_STATE_REJECTED"}
def msg(role, text, **kw): return {"messageId": uuid.uuid4().hex, "role": role, "parts": [{"text": text}], **kw}
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, x): b = json.dumps(x).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self): self.send(CARD)
    def do_POST(self):
        r = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); p = r["params"]
        if r["method"] == "SendMessage":
            m = p["message"]; t = TASKS.setdefault(m.get("taskId") or uuid.uuid4().hex, {}); 
            if not t: t.update(id=next(k for k, v in TASKS.items() if v is t), contextId=uuid.uuid4().hex)
            step(t, m["parts"][0]["text"]); res = {"task": t}
        else: res = TASKS[p["id"]]
        self.send({"jsonrpc": "2.0", "id": r["id"], "result": res})
s = HTTPServer(("127.0.0.1", PORT), H); threading.Thread(target=s.serve_forever, daemon=True).start()
card = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/.well-known/agent-card.json")); ParseDict(card, T.AgentCard()); print("1 the card:", card["name"], "|", [k["name"] for k in card["skills"]], "| speaks", card["supportedInterfaces"][0]["protocolBinding"], card["supportedInterfaces"][0]["protocolVersion"])
def call(method, params): return json.load(urllib.request.urlopen(urllib.request.Request(card["supportedInterfaces"][0]["url"], json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(), {"Content-Type": "application/json", "A2A-Version": "1.0"})))["result"]
say = lambda t: (ParseDict(t, T.Task()), print("  ", t["status"]["state"], "|", (t["status"].get("message") or {"parts": [{"text": ""}]})["parts"][0]["text"], json.dumps(t.get("artifacts", [{}])[0].get("parts", ""))))
m = {"message": msg("ROLE_USER", "Where is parcel KH123456789? The customer has been waiting since 28 June.")}; ParseDict(m, T.SendMessageRequest()); t = call("SendMessage", m)["task"]; print("2 task given:"); say(t)
t = call("SendMessage", {"message": msg("ROLE_USER", "Yes, please.", taskId=t["id"], contextId=t["contextId"])})["task"]; print("3 question answered:"); say(t); print("4 asked again later (GetTask):"); say(call("GetTask", {"id": t["id"]})); print("\nall messages fit the official A2A types; the shop never saw how the courier's agent works inside")
