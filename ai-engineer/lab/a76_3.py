# Purpose: who may do what? The same server with a door: it checks a signed ticket (OAuth token): is it real, is it for this server, is it still valid, what is allowed with it? Six visitors try it.
import asyncio, base64, hashlib, hmac, json, subprocess, sys, time, urllib.error, urllib.request
SECRET, HERE = b"only the login service knows this", "http://127.0.0.1:8781/mcp"; b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def ticket(user, scopes, aud=HERE, minutes=15, secret=SECRET): p = b64(json.dumps({"sub": user, "scope": scopes, "aud": aud, "exp": int(time.time() + 60 * minutes)}).encode()); return p + "." + b64(hmac.new(secret, p.encode(), hashlib.sha256).digest())          # in real life the login service signs with a private key (RS256) and the server only knows the public one
def serve():
    from mcp.server import MCPServer; from mcp.server.auth.middleware.auth_context import get_access_token; from mcp.server.auth.provider import AccessToken; from mcp.server.auth.settings import AuthSettings; from mcp.server.mcpserver.exceptions import ToolError
    class Door:
        async def verify_token(self, token):
            p, _, s = token.partition(".")
            if not hmac.compare_digest(s, b64(hmac.new(SECRET, p.encode(), hashlib.sha256).digest())): return None                                                       # 1. real?
            c = json.loads(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4))); return AccessToken(token=token, client_id="chat-app", subject=c["sub"], scopes=c["scope"].split(), expires_at=c["exp"], resource=c["aud"]) if c["aud"] == HERE and c["exp"] > time.time() else None    # 2. for me? 3. still valid?
    shop = MCPServer("shop", token_verifier=Door(), auth=AuthSettings(issuer_url="https://login.kaveri.example", resource_server_url=HERE, required_scopes=["orders:read"]))
    @shop.tool()
    def my_orders() -> str: "Orders of the person who is logged in."; t = get_access_token(); return f"orders of {t.subject}: 1071"                                            # whose? The ticket says it, never the model
    @shop.tool()
    def cancel(order: int) -> str:
        "Cancel an order."
        if "orders:write" not in get_access_token().scopes: raise ToolError("your login only allows reading (orders:write is missing)")                                          # 4. allowed?
        return f"order {order} cancelled"
    shop.run("streamable-http", port=8781)
if "serve" in sys.argv: serve(); sys.exit()
def call(tool, args, token):
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": args, "_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientInfo": {"name": "x", "version": "1"}, "io.modelcontextprotocol/clientCapabilities": {}}}}
    try: t = urllib.request.urlopen(urllib.request.Request(HERE, json.dumps(body).encode(), {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2026-07-28", "Mcp-Method": "tools/call", "Mcp-Name": tool, **({"Authorization": "Bearer " + token} if token else {})}), timeout=5).read().decode(); return json.loads(next((l[6:] for l in t.splitlines() if l.startswith("data: ")), t))["result"]["content"][0]["text"]
    except urllib.error.HTTPError as e: return f"HTTP {e.code}  " + (e.headers.get("WWW-Authenticate") or "")[:200]
P = subprocess.Popen([sys.executable, __file__, "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(100):
        try: call("my_orders", {}, ""); break
        except OSError: time.sleep(.1)
    for who, tool, args, tok in (("no ticket", "my_orders", {}, ""), ("ticket forged", "my_orders", {}, ticket("lata", "orders:read", secret=b"guessed")), ("ticket for another server", "my_orders", {}, ticket("lata", "orders:read", aud="https://mail.example/mcp")), ("expired", "my_orders", {}, ticket("lata", "orders:read", minutes=-1)), ("Lata, reading", "my_orders", {}, ticket("lata", "orders:read")), ("Lata, reading only", "cancel", {"order": 1071}, ticket("lata", "orders:read")), ("Lata, may write", "cancel", {"order": 1071}, ticket("lata", "orders:read orders:write"))): print(f"{who:26} {tool:10} → {call(tool, args, tok)}")
finally: P.kill()
