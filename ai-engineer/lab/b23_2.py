# Purpose: Terraform for the whole stack: read both versions of the stack (b23_main.tf, b23_fixed.tf, next to this file), list what they create, and run checkov, a real policy scanner, on each. No cloud account needed: the files are checked, not applied.
import collections, json, os, shutil, subprocess, tempfile
import hcl2
here = os.path.dirname(os.path.abspath(__file__))
THEME = {"KMS": "encryption", "encrypt": "encryption", "IAM": "permissions", "Role": "permissions", "security group": "network", "public IP": "network", "HTTPS": "network", "TLS": "network",
         "HTTP": "network", "WAF": "network", "headers": "network", "log": "logging", "Log": "logging", "retention": "logging", "insights": "logging", "ECR": "images", "root filesystem": "containers",
         "deletion": "teardown", "rotation": "secrets", "Healthcheck": "health"}
def theme(name): return next((t for k, t in THEME.items() if k in name), "other")
def check(tf):
    d = tempfile.mkdtemp(); shutil.copy(f"{here}/{tf}", f"{d}/main.tf")
    out = subprocess.run(["checkov", "-d", d, "--framework", "terraform", "--compact", "-o", "json", "--skip-download"], capture_output=True, text=True).stdout
    r = json.loads(out); r = r[0] if isinstance(r, list) else r; return r["summary"], r["results"]["failed_checks"], r["results"].get("skipped_checks", [])
for tf in ("b23_main.tf", "b23_fixed.tf"):
    doc = hcl2.load(open(f"{here}/{tf}")); kinds = collections.Counter(k for block in doc.get("resource", []) for k in block)
    s, failed, skipped = check(tf)
    print(f"{tf}: {sum(kinds.values())} resources ({', '.join(f'{v}× {k.replace(chr(97) + chr(119) + chr(115) + chr(95), '')}' for k, v in kinds.most_common(4))}, …)")
    print(f"   checkov: {s['passed']} passed, {s['failed']} failed, {s['skipped']} skipped on purpose")
    if failed: print("   failed, by theme:", ", ".join(f"{t} {n}" for t, n in collections.Counter(theme(c["check_name"]) for c in failed).most_common()))
    for c in skipped: print(f"   skipped {c['check_id']}: {c['check_result'].get('suppress_comment', '')}")
print("\nnot found by this scan: the key written as plain text in the first version (b23_main.tf line 56); the secret scan in b23_1 found it")
