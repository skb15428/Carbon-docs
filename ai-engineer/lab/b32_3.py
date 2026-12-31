# Purpose: reviewing generated code: twelve snippets with the kinds of mistakes AI tools make (an invented API, an invented package, an off-by-one, a mutable default, SQL built from text, a key in the code, a swallowed error, TLS turned off, a time-zone-less date, md5 for passwords, eval of user input, and a wrong business rule). Each goes through tests, ruff, mypy and an import check; the table shows what each check catches and what only a human reading it would.
import os, re, subprocess, sys, tempfile
SNIPPETS = {
 "invented API": ("import json\ndef load(s: str) -> dict:\n    return json.parse(s)\n", "load('{}') == {}"),
 "invented package": ("from indian_numbers import format_inr\ndef inr(x: float) -> str:\n    return format_inr(x)\n", "inr(1000) == '₹1,000.00'"),
 "off-by-one page": ("def page(items: list, n: int, size: int = 10) -> list:\n    return items[n * size : n * size + size - 1]\n", "page(list(range(30)), 1) == list(range(10, 20))"),
 "mutable default": ("def add(item: str, cart: list = []) -> list:\n    cart.append(item)\n    return cart\n", "add('a') == ['a'] and add('b') == ['b']"),
 "SQL from text": ("import sqlite3\ndef orders(db: sqlite3.Connection, name: str) -> list:\n    return db.execute(f\"SELECT * FROM orders WHERE name = '{name}'\").fetchall()\n", None),
 "key in the code": ("API_KEY = \"sk-live-4f9a8b7c6d5e4f3a2b1c\"\ndef headers() -> dict:\n    return {\"Authorization\": f\"Bearer {API_KEY}\"}\n", None),
 "error swallowed": ("def total(prices: list[str]) -> float:\n    s = 0.0\n    for p in prices:\n        try:\n            s += float(p)\n        except:\n            pass\n    return s\n", "total(['10', 'x', '5']) == 15.0"),
 "TLS turned off": ("import requests\ndef track(url: str) -> dict:\n    return requests.get(url, verify=False, timeout=5).json()\n", None),
 "date without zone": ("from datetime import datetime, timedelta\ndef due() -> datetime:\n    return datetime.now() + timedelta(days=3)\n", None),
 "md5 for passwords": ("import hashlib\ndef hash_password(p: str) -> str:\n    return hashlib.md5(p.encode()).hexdigest()\n", None),
 "eval of user input": ("def calc(expr: str) -> float:\n    return eval(expr)\n", "calc('2 + 3') == 5"),
 "wrong business rule": ("def final_price(price: float, discount: float) -> float:\n    \"\"\"GST of 18% is charged on the price after the discount.\"\"\"\n    return price * 1.18 - discount\n", "final_price(1000, 100) == 1062.0"),
}
d = tempfile.mkdtemp(); RUFF = ["ruff", "check", "--select", "E,F,B,S,DTZ,BLE", "--ignore", "E501", "--output-format", "concise", "--no-cache"]
def check(name, code, test):
    f = os.path.join(d, name.replace(" ", "_") + ".py"); open(f, "w").write(code)
    t = "—"
    if test:
        r = subprocess.run([sys.executable, "-c", code + f"\nprint({test})"], capture_output=True, text=True, timeout=20)
        t = "pass" if r.stdout.strip().endswith("True") else "FAIL"
    imp = subprocess.run([sys.executable, "-c", f"import importlib.util as u, sys; sys.path.insert(0, {d!r}); s = u.spec_from_file_location('m', {f!r}); m = u.module_from_spec(s); s.loader.exec_module(m)"], capture_output=True, text=True, timeout=20)
    ru = subprocess.run(RUFF + [f], capture_output=True, text=True).stdout
    codes = sorted({l.split(" ")[1] for l in ru.splitlines() if l.startswith(f)})
    my = subprocess.run(["mypy", "--no-error-summary", "--ignore-missing-imports" if name != "invented package" else "--strict-optional", f], capture_output=True, text=True).stdout
    sec = "found" if re.search(r"sk-(live|test)-[A-Za-z0-9]{12,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY", code) else "—"   # what a secret scanner looks for
    return t, ("FAIL" if imp.returncode else "ok"), ",".join(codes) or "—", "error" if ": error:" in my else "—", sec
print(f"{'snippet':20} {'tests':>6} {'import':>7} {'ruff (rule)':>16} {'mypy':>6} {'secrets':>8}")
caught = {"tests": 0, "import": 0, "ruff": 0, "mypy": 0, "secrets": 0}; nobody = []
for name, (code, test) in SNIPPETS.items():
    t, imp, ru, my, sec = check(name, code, test)
    print(f"{name:20} {t:>6} {imp:>7} {ru:>16} {my:>6} {sec:>8}")
    hit = {"tests": t == "FAIL", "import": imp == "FAIL", "ruff": ru != "—", "mypy": my == "error", "secrets": sec == "found"}
    for k, v in hit.items(): caught[k] += v
    if not any(hit.values()): nobody.append(name)
print(f"\ncaught by tests {caught['tests']}, by importing {caught['import']}, by ruff {caught['ruff']}, by mypy {caught['mypy']}, by a secret scan {caught['secrets']} (of 12)")
print(f"caught by none of them: {', '.join(nobody) or 'none'}; no single check caught more than {max(caught.values())}")
print("the swallowed error passed its test; the wrong GST rule failed only because its test was written from the spec, not by the same tool")
