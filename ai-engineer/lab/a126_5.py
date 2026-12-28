# Purpose: where do passwords end up? In the text, in the memory of the tool, in the log. A search through all three, once with the password as a value, once with only its place in a vault.
import json, re
from ground import Cloud, apply, plan, show
PATTERN = re.compile(r"(sk-[\w-]{12,}|(?<=password\": \")[^\"@]+)")
def find(name, text): m = PATTERN.findall(text); return f"  {name:22} {'FOUND: ' + m[0][:9] + '…' if m else 'nothing'}"
if __name__ == "__main__":
    for title, pw, key in (("as a value", "hunter2-kaveri", "sk-live-9f2c81d0aa17"), ("only the place in the vault", "@vault.db", "@vault.model")):
        C, S = Cloud(), {}; w = {"vault.db": dict(owner="assistant"), "vault.model": dict(owner="assistant"), "database.chat": dict(size=2, password=pw), "app.chat": dict(model_key=key)}; P = plan(w, S, C); apply(w, S, C); w2 = {**w, "app.chat": dict(model_key=key, copies=2)}; print(title); print(find("text in the repository", json.dumps(w))); print(find("memory (state)", json.dumps(S))); print(find("log of the run", show(plan(w2, S, C)) + json.dumps(P) + json.dumps(w2)))
