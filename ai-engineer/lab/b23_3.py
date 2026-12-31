# Purpose: evals in the pipeline: a deployment pipeline written as a GitHub Actions file, and a small runner that carries out its steps here, in order, stopping at the first failure. Three changes go through it.
import os, subprocess, time, yaml
WORKFLOW = """
name: deploy
on: { push: { branches: [main] } }
jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - name: check the infrastructure
        run: set -o pipefail; checkov -f $TF --framework terraform --compact --skip-download | grep "Passed checks"
      - name: eval gate (the B17 exam, candidate vs the version in production)
        run: python3 -c "import sys; from b17_6 import gate; sys.exit(gate('v3 + 8 passages', '$CANDIDATE'))"
      - name: build and push the image
        run: echo "docker build -t kaveri-assistant:$SHA . && docker push"
      - name: deploy as a 5% canary
        run: echo "terraform apply -var image_tag=$SHA -var canary_weight=5"
"""
here = os.path.dirname(os.path.abspath(__file__))
def run(change, env):
    print(f"\n{change}")
    for step in yaml.safe_load(WORKFLOW)["jobs"]["release"]["steps"]:
        t = time.time(); r = subprocess.run(["bash", "-c", step["run"]], cwd=here, env={**os.environ, **env}, capture_output=True, text=True)
        print(f"  {'ok  ' if r.returncode == 0 else 'FAIL'} {step['name']:67} {time.time() - t:5.1f} s")
        if r.returncode:
            print("       " + (r.stdout.strip().splitlines() or ["(no output)"])[-1][:110]); print("  → stopped: nothing was built or deployed"); return
    print("  → deployed as a canary")
run("1. prompt v6 (“refuses when nothing fits”), infrastructure as fixed", {"TF": "b23_fixed.tf", "CANDIDATE": "v6 + refuses when nothing fits", "SHA": "a1b2c3"})
run("2. prompt v7 (“polite”), infrastructure as fixed", {"TF": "b23_fixed.tf", "CANDIDATE": "v7 + polite", "SHA": "d4e5f6"})
run("3. prompt v6, but someone pushed the first version of the infrastructure", {"TF": "b23_main.tf", "CANDIDATE": "v6 + refuses when nothing fits", "SHA": "a1b2c3"})
print("\n(the build and deploy steps only print here: this machine has no Docker daemon and no cloud account)")
