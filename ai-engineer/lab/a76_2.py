# Purpose: what goes over the line. Starts the server twice (like two machines behind a load balancer) and sends raw HTTP requests, alternately to one and the other. With the version 2026-07-28 that works, because each request carries everything with it.
import json, os, subprocess, sys, time, urllib.error, urllib.request
CODE = "import mcp_shop, sys; mcp_shop.shop.run('streamable-http', port=int(sys.argv[1]))"
S = [subprocess.Popen([sys.executable, "-c", CODE, str(p)], env={**os.environ, **({"STATE_KEY": "x" * 40} if p > 8772 else {})}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for p in (8771, 8772, 8773, 8774)]   # 3 and 4 share a secret, 1 and 2 don't
META = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientInfo": {"name": "by-hand", "version": "1"}, "io.modelcontextprotocol/clientCapabilities": {"elicitation": {"form": {}}}}
def post(port, method, params, name=None, show=False):
    body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": {**params, "_meta": META}}; head = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2026-07-28", "Mcp-Method": method, **({"Mcp-Name": name} if name else {})}
    if show: print("POST /mcp\n" + "\n".join(f"{k}: {v}" for k, v in head.items() if k[0] == "M") + "\n" + json.dumps({**body, "params": {**params, "_meta": "{version, client, capabilities}"}}))
    try: r = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/mcp", json.dumps(body).encode(), head), timeout=5); t = r.read().decode()
    except urllib.error.HTTPError as e: return {"HTTP": e.code, "text": e.read().decode()[:160]}
    return json.loads(next((l[6:] for l in t.splitlines() if l.startswith("data: ")), t))
try:
    for p in (8771, 8772, 8773, 8774):
        for _ in range(150):
            try: post(p, "server/discover", {}); break
            except OSError: time.sleep(.1)
    r = post(8771, "tools/call", {"name": "find_order", "arguments": {"order": 1071}}, "find_order", show=True)["result"]; print("→", r["content"][0]["text"].replace("\n", ""))
    print("\nalternately to two machines, no log-in, no session:"); [print(f"  machine {p - 8770}: {m:15} →", f(post(p, m, a, n)["result"])) for p, m, a, n, f in ((8771, "server/discover", {}, None, lambda r: r["supportedVersions"]), (8772, "tools/list", {}, None, lambda r: f"{len(r['tools'])} tools, may be kept for {r['ttlMs'] // 1000} s ({r['cacheScope']})"), (8771, "tools/call", {"name": "find_order", "arguments": {"order": 1051}}, "find_order", lambda r: r["content"][0]["text"].replace("\n", "")), (8772, "tools/call", {"name": "find_order", "arguments": {"order": 1042}}, "find_order", lambda r: r["content"][0]["text"].replace("\n", "")))]
    for a, b in ((8771, 8772), (8773, 8774)):
        r = post(a, "tools/call", {"name": "refund", "arguments": {"order": 1071}}, "refund")["result"]; k = list(r["inputRequests"])[0]; print(f"\nmachine {a - 8770}, refund: {r['resultType']}: “{r['inputRequests'][k]['params']['message']}”, state {r['requestState'][:14]}…")
        x = post(b, "tools/call", {"name": "refund", "arguments": {"order": 1071}, "inputResponses": {k: {"action": "accept", "content": {"confirm": True}}}, "requestState": r["requestState"]}, "refund"); print(f"machine {b - 8770} gets the yes ({'the same secret' if a > 8772 else 'a secret of its own'}):", x["result"]["content"][0]["text"] if "result" in x else f"refused, {json.loads(x['text'] + ('' if x['text'].endswith('}') else ''))['error']['message'] if x['text'].endswith('}') else 'Invalid or expired requestState'}")
finally: [s.kill() for s in S]
