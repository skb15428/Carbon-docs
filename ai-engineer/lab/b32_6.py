# Purpose: exercise solution: a review gate for AI-written changes, run before anyone reads the diff: secrets, imports that don’t exist, ruff’s bug and security rules, and new functions with no test that mentions them. Checked on three changes: a clean one, a risky one and one without tests.
import ast, importlib.util, os, re, subprocess, tempfile, textwrap
SECRET = re.compile(r"sk-(live|test)-[A-Za-z0-9]{12,}|rzp_live_[A-Za-z0-9]{12,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY")
def review_gate(files: dict[str, str]) -> list[str]:
    problems, d = [], tempfile.mkdtemp()
    tests = "\n".join(t for p, t in files.items() if os.path.basename(p).startswith("test_"))
    for path, text in files.items():
        if SECRET.search(text): problems.append(f"{path}: looks like a secret")
        tree = ast.parse(text)
        for node in ast.walk(tree):
            mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) and node.module and node.level == 0 else []
            for m in mods:
                if m.split(".")[0] not in {p.split("/")[0].removesuffix(".py") for p in files} and importlib.util.find_spec(m.split(".")[0]) is None:
                    problems.append(f"{path}: imports {m}, which isn’t installed (invented?)")
        if not os.path.basename(path).startswith("test_"):
            for f in [n.name for n in tree.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("_")]:
                if not re.search(rf"\b{f}\b", tests): problems.append(f"{path}: {f}() has no test")
        p = os.path.join(d, os.path.basename(path)); open(p, "w").write(text)
        out = subprocess.run(["ruff", "check", "--select", "B,S,E722,DTZ", "--ignore", "S101", "--output-format", "concise", "--no-cache", p], capture_output=True, text=True).stdout
        problems += [f"{path}: ruff {l.split(' ', 2)[1]} {textwrap.shorten(l.split(' ', 2)[2], 56, placeholder=' …')}" for l in out.splitlines() if l.startswith(p)]
    return problems
clean = {"app/slots.py": "def merge_slots(slots):\n    out = []\n    for a, b in sorted(slots):\n        if out and a <= out[-1][1]:\n            out[-1] = (out[-1][0], max(out[-1][1], b))\n        else:\n            out.append((a, b))\n    return out\n",
         "tests/test_slots.py": "from app.slots import merge_slots\n\ndef test_merge():\n    assert merge_slots([(1, 3), (2, 6)]) == [(1, 6)]\n"}
risky = {"app/pay.py": "import hashlib\nfrom razorpay_helpers import sign\nKEY = \"rzp_live_Q2w3E4r5T6y7U8i9\"\n\ndef hash_password(p):\n    return hashlib.md5(p.encode()).hexdigest()\n\ndef run(expr):\n    return eval(expr)\n",
         "tests/test_pay.py": "from app.pay import hash_password, run\n\ndef test_hash():\n    assert hash_password('a')\n\ndef test_run():\n    assert run('1') == 1\n"}
untested = {"app/slots.py": clean["app/slots.py"] + "\ndef split_slot(s, at):\n    return [(s[0], at), (at, s[1])]\n", "tests/test_slots.py": clean["tests/test_slots.py"]}
for name, change in (("clean change", clean), ("risky change", risky), ("missing a test", untested)):
    found = review_gate(change); print(f"{name}: {len(found)} problem{'s' if len(found) != 1 else ''}" + "".join(f"\n  {p}" for p in found))
assert review_gate(clean) == []
r = " ".join(review_gate(risky)); assert all(k in r for k in ("secret", "razorpay_helpers", "S324", "S307"))
assert review_gate(untested) == ["app/slots.py: split_slot() has no test"]
print("everything right")
