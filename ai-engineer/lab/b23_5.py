# Purpose: tear it all down: what the stack costs every month even with no users, what stops “terraform destroy” from finishing, and a search for leftovers in an account (the inventory here is invented, the prices are list prices).
import json, os, hcl2
here = os.path.dirname(os.path.abspath(__file__)); RS = 90                     # ₹ per dollar
H = 730                                                                           # hours in a month
IDLE = [("load balancer", .0225 * H + .008 * H), ("2 Fargate tasks, 0.5 vCPU + 1 GB", 2 * (.5 * .04048 + 1 * .004445) * H), ("NAT gateway (the private app needs it to reach out)", .045 * H),
        ("KMS key", 1.0), ("secret", .40), ("logs and images, a few GB", .5)]
print("costs every month with no users at all (US list prices, roughly):")
for what, usd in IDLE: print(f"  {what:58} ${usd:6.2f}  ₹{usd * RS:6,.0f}")
tot = sum(u for _, u in IDLE); print(f"  {'together':58} ${tot:6.2f}  ₹{tot * RS:6,.0f}  ← the bill for forgetting it")

def blockers(tf):
    res = {k: v for block in hcl2.load(open(f"{here}/{tf}"))["resource"] for k, v in block.items()}; out = []
    val = lambda body, key: body.get(key, [None])[0]                         # the parser wraps every value in a list
    for name, body in res.get("aws_ecr_repository", {}).items():
        if not val(body, "force_delete"): out.append("image registry: not deleted while it holds images (needs force_delete = true)")
    for name, body in res.get("aws_secretsmanager_secret", {}).items():
        if val(body, "recovery_window_in_days") is None: out.append("secret: kept 30 days after delete; the same name can't be reused (recovery_window_in_days)")
    for name, body in res.get("aws_kms_key", {}).items():
        if val(body, "deletion_window_in_days") is None: out.append("KMS key: deleted only after 30 days (deletion_window_in_days)")
    for name, body in res.get("aws_lb", {}).items():
        if val(body, "enable_deletion_protection"): out.append("load balancer: deletion protection on")
    return out
print("\nwhat gets in the way of “terraform destroy” in b23_fixed.tf:")
for b in blockers("b23_fixed.tf"): print("  -", b)

INVENTORY = [  # invented: what a real account often looks like after a few months of experiments
    {"id": "alb/kaveri-assistant", "tags": {"project": "kaveri-assistant", "ttl": "2027-03-31"}, "usd": 22.3, "in_state": True},
    {"id": "ecs/kaveri-assistant x2", "tags": {"project": "kaveri-assistant", "ttl": "2027-03-31"}, "usd": 36.0, "in_state": True},
    {"id": "ec2/g5.xlarge 'vllm-test'", "tags": {"owner": "ravi"}, "usd": 1.006 * H, "in_state": False},
    {"id": "ebs/500 GB, not attached", "tags": {}, "usd": 40.0, "in_state": False},
    {"id": "nat/old-experiments", "tags": {"project": "rag-poc", "ttl": "2026-09-30"}, "usd": 32.9, "in_state": False},
    {"id": "s3/kaveri-tmp (public)", "tags": {}, "usd": 2.1, "in_state": False}]
TODAY = "2026-12-31"
print(f"\nleftovers in the account on {TODAY}:")
waste = 0
for r in INVENTORY:
    why = [] if r["in_state"] else ["not in any Terraform state"]
    if "project" not in r["tags"]: why.append("no project tag")
    if r["tags"].get("ttl", "9999") < TODAY: why.append(f"ttl {r['tags']['ttl']} passed")
    if why and not r["in_state"]: waste += r["usd"]; print(f"  {r['id']:28} ${r['usd']:7.2f} a month  ({', '.join(why)})")
print(f"  waste: ${waste:,.0f} a month = ₹{waste * RS:,.0f}; the forgotten GPU alone ₹{1.006 * H * RS:,.0f}")
