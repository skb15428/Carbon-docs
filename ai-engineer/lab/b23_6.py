# Purpose: exercise solution: make the stack tear down in one command and leave nothing behind: the three settings that block “terraform destroy”, added to a copy of the fixed file, then checked again with the parser and with checkov.
import json, os, shutil, subprocess, tempfile, hcl2
here = os.path.dirname(os.path.abspath(__file__))
tf = open(f"{here}/b23_fixed.tf").read()
tf = tf.replace('image_tag_mutability = "IMMUTABLE"', 'image_tag_mutability = "IMMUTABLE"\n  force_delete         = true                      # delete the registry with its images')
tf = tf.replace('kms_key_id = aws_kms_key.app.arn\n  tags       = local.tags\n}', 'kms_key_id = aws_kms_key.app.arn\n  recovery_window_in_days = 0                       # delete at once: the name is free again\n  tags       = local.tags\n}', 1)
tf = tf.replace('enable_key_rotation = true', 'enable_key_rotation = true\n  deletion_window_in_days = 7                       # the shortest wait AWS allows')
out = tempfile.mkdtemp(); open(f"{out}/main.tf", "w").write(tf)
res = {k: v for block in hcl2.load(open(f"{out}/main.tf"))["resource"] for k, v in block.items()}
v = lambda body, key: body.get(key, [None])[0]                         # the parser wraps every value in a list
ok = {"registry force_delete": v(res["aws_ecr_repository"]["app"], "force_delete") is True,
      "secret recovery window 0": v(res["aws_secretsmanager_secret"]["model_key"], "recovery_window_in_days") == 0,
      "key deletion window 7": v(res["aws_kms_key"]["app"], "deletion_window_in_days") == 7,
      "load balancer unprotected": not v(res["aws_lb"]["web"], "enable_deletion_protection")}
for k, v in ok.items(): print(f"  {k:28} {'ok' if v else 'MISSING'}")
r = json.loads(subprocess.run(["checkov", "-d", out, "--framework", "terraform", "--compact", "-o", "json", "--skip-download"], capture_output=True, text=True).stdout)
r = r[0] if isinstance(r, list) else r; print(f"checkov on the teardown-ready copy: {r['summary']['passed']} passed, {r['summary']['failed']} failed, {r['summary']['skipped']} skipped")
assert all(ok.values()) and r["summary"]["failed"] == 0; print("everything right")
