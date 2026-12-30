# Purpose: step 3: a login. The HTTP server checks a signed ticket: real, for this server, not expired. And the ticket decides what can be read: with "handbook:staff" the staff sections too. Six visitors try it.
import asyncio, base64, hashlib, hmac, json, os, subprocess, sys, time
SECRET, HERE = b"known only to the login service", "http://127.0.0.1:8791/mcp"; b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def ticket(user, scopes, aud=HERE, minutes=15, secret=SECRET): p = b64(json.dumps({"sub": user, "scope": scopes, "aud": aud, "exp": int(time.time() + 60 * minutes)}).encode()); return p + "." + b64(hmac.new(secret, p.encode(), hashlib.sha256).digest())
def serve():
    import b14_1; from mcp.server.auth.middleware.auth_context import get_access_token; from mcp.server.auth.provider import AccessToken; from mcp.server.auth.settings import AuthSettings
    class Door:
        async def verify_token(self, token):
            p, _, s = token.partition(".")
            if not hmac.compare_digest(s, b64(hmac.new(SECRET, p.encode(), hashlib.sha256).digest())): return None          # signed by the login service?
            c = json.loads(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4)))
            return AccessToken(token=token, client_id="chat", subject=c["sub"], scopes=c["scope"].split(), expires_at=c["exp"], resource=c["aud"]) if c["aud"] == HERE and c["exp"] > time.time() else None          # for me, and still valid?
    s = b14_1.hb; s.settings.auth = AuthSettings(issuer_url="https://login.kaveri.example", resource_server_url=HERE, required_scopes=["handbook:read"]); s._token_verifier = Door()
    old = b14_1.visible
    def visible(i): b14_1.WHO["staff"] = "handbook:staff" in (get_access_token().scopes if get_access_token() else []); return old(i)          # the ticket decides, never the model
    b14_1.visible = visible; s.run("streamable-http", port=8791)
if "serve" in sys.argv: serve(); sys.exit()
async def visit(name, token):
    import httpx; h = await httpx.AsyncClient().post(HERE, json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "x", "version": "1"}}}, headers={"Accept": "application/json, text/event-stream", **({"Authorization": f"Bearer {token}"} if token else {})})
    if h.status_code == 401: print(f"{name:28} → refused: HTTP 401, {h.headers.get('www-authenticate', '')[:70]}"); return
    try:
        async with _client(token) as c: r = await c.call_tool("search_handbook", {"question": "How much goodwill may a team leader give?", "k": 1}); print(f"{name:28} → best section: {r.structured_content['result'][0]['id']}")
    except Exception as e:
        def find(x): return x if hasattr(x, "response") else next((y for y in map(find, getattr(x, "exceptions", ())) if y), None)
        h = find(e); print(f"{name:28} → refused: HTTP {h.response.status_code if h else '?'}")
def _client(token):
    from mcp import Client; from mcp.client.streamable_http import streamable_http_client; import httpx
    return Client(streamable_http_client(HERE, http_client=httpx.AsyncClient(headers={"Authorization": f"Bearer {token}"} if token else {}, timeout=30)))
async def main():
    for name, t in (("no ticket", ""), ("forged ticket", ticket("asha", "handbook:read", secret=b"guess")), ("expired ticket", ticket("asha", "handbook:read", minutes=-1)), ("ticket for another server", ticket("asha", "handbook:read", aud="http://other/mcp")), ("customer Asha", ticket("asha", "handbook:read")), ("team leader Ravi", ticket("ravi", "handbook:read handbook:staff"))): await visit(name, t)
P = subprocess.Popen([sys.executable, __file__, "serve"], env=dict(os.environ), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    import urllib.request
    for _ in range(200):
        try: urllib.request.urlopen(HERE, timeout=1)
        except Exception as e:
            if "401" in str(e) or "405" in str(e) or "406" in str(e) or "400" in str(e): break
            time.sleep(.25)
    asyncio.run(main())
finally: P.terminate()
