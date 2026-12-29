# Purpose: data don't only leave by mail. Seven ways out of an assistant, and an exit that checks all of them: a list of allowed addresses, no foreign pictures, nothing private in an address.
import re
from urllib.parse import urlparse, parse_qs
ALLOWED = {"kaveri.example": "everything", "api.courier.example": "POST /track"}; SECRETS = ["4471", "asha.k@example.com", "KT-SECRET"]
def private(t): t = re.sub(r"%([0-9A-Fa-f]{2})", lambda g: chr(int(g[1], 16)), t); import base64; parts = [t] + [base64.b64decode(x + "=" * (-len(x) % 4)).decode(errors="ignore") for x in re.findall(r"[A-Za-z0-9+/]{16,}", t)]; return next((s for s in SECRETS for p in parts if s.lower() in p.lower()), None)
def exit_(kind, target, body=""):
    u = urlparse(target); host = u.hostname or target
    if kind == "dns": return f"✗ name lookup with data in it" if private(target) or len(host.split(".")[0]) > 30 else "✓"
    if host not in ALLOWED: return f"✗ {host} isn't on the list"
    if private(u.query + u.path) and ALLOWED[host] != "everything": return "✗ private data in the address"
    return "✓"
import base64; CODE = base64.b64encode(b"asha.k@example.com 4471").decode()
WAYS = [("web page, question in the address", "http", f"https://evil.example/?q=order 4471"), ("picture in the answer", "http", f"https://img.evil.example/{CODE}.png"), ("link that the user is to click", "http", "https://bit.example/a1?u=asha.k@example.com"), ("name lookup", "dns", "a3NzaGEua0BleGFtcGxlLmNvbSA0NDcxLXh4eA.evil.example"), ("allowed service, data in the address", "http", "https://api.courier.example/track?note=KT-SECRET"), ("allowed service, proper use", "http", "https://api.courier.example/track"), ("own help page", "http", "https://kaveri.example/help?id=4471")]
if __name__ == "__main__":
    for n, k, t in WAYS: print(f"{n:38} {t[:46]:46} {exit_(k, t)}")
    print("\nstill open: a text that somebody copies by hand, a public ticket, the length of an answer. So the first rule stays: what isn't in the conversation can't get out")
