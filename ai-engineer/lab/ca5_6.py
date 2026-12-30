# Purpose: before code leaves the computer: which files never go along, which keys are covered, and what's in the log? A gate that runs on the developer's machine, with a test.
import fnmatch, hashlib, math, re
NEVER = ["*.env", "*.pem", "secrets/*", "*id_rsa*", "customers/*.csv"]
KEYS = [r"(?:sk|ghp|AKIA)[-_A-Za-z0-9]{12,}", r"(?i)(?:password|token|secret)\s*[=:]\s*['\"][^'\"]{6,}['\"]", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"]
def odd(s): n = {c: s.count(c) for c in s}; return -sum(v / len(s) * math.log2(v / len(s)) for v in n.values())          # how mixed up is it? keys lie above 4 bits per character
def gate(path, text):
    if any(fnmatch.fnmatch(path, p) for p in NEVER): return None, ["file never leaves"]
    found = []
    for k in KEYS: text, n = re.subn(k, "<KEY>", text); found += ["pattern"] * n
    for w in re.findall(r"['\"]([A-Za-z0-9+/_\-]{24,})['\"]", text):
        if odd(w) > 4: text = text.replace(w, "<KEY>"); found.append("looks random")
    return text, found
def log(path, text, user): return dict(user=hashlib.sha256(user.encode()).hexdigest()[:8], language=path.rsplit(".", 1)[-1], tokens=len(text) // 4)          # no code, no file name, no name
if __name__ == "__main__":
    T = {"app/config.env": "PASSWORD=hunter22", "app/pay.py": "client = Client('sk-live-8f3a91c2d4e5')\nretries = 3", "app/db.py": "password = 'Mango!2026'\nhost = 'db.internal'", "app/cloud.py": "k = 'q8Zr3VbT0xYc7LmK2pWd9NfJ'", "app/bill.py": "def total(items): return sum(items)"}
    for p, t in T.items(): out, f = gate(p, t); print(f"{p:15} → {'stays here' if out is None else out.splitlines()[0]:42} {', '.join(f)}")
    print("in the log:", log("app/bill.py", T["app/bill.py"], "asha")); assert "sk-live" not in gate("app/pay.py", T["app/pay.py"])[0] and gate("app/bill.py", T["app/bill.py"])[1] == []
