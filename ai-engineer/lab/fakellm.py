# Purpose: a stand-in for a model service. Speaks the same language as OpenAI-compatible services, plays its answers from a list, and writes down everything it's sent. With this you can look at what a framework really sends, and test agents without costs.
import json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
class Fake:
    def __init__(self, script): self.script, self.seen, self.n = script, [], 0; S = self
    def start(self):
        me = self
        class H(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); me.seen.append((self.path, body)); move = me.script[min(me.n, len(me.script) - 1)]; me.n += 1
                msg = {"role": "assistant", "content": move} if isinstance(move, str) else {"role": "assistant", "content": None, "tool_calls": [{"id": f"call_{me.n}_{i}", "type": "function", "function": {"name": n, "arguments": json.dumps(a)}} for i, (n, a) in enumerate(move)]}
                out = json.dumps({"id": f"x{me.n}", "object": "chat.completion", "created": 0, "model": body.get("model", "fake"), "choices": [{"index": 0, "message": msg, "finish_reason": "stop" if isinstance(move, str) else "tool_calls"}], "usage": {"prompt_tokens": len(json.dumps(body)) // 4, "completion_tokens": 20, "total_tokens": len(json.dumps(body)) // 4 + 20}}).encode()
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=self.server.serve_forever, daemon=True).start(); self.url = f"http://127.0.0.1:{self.server.server_port}/v1"; return self
