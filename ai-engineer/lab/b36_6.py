# Purpose: the exercise. Before posting either change, check that nobody did it already, using the projects' own history: every commit that touched the adapter-loading lines, commits about quiet logs, and gguf-py commits about copying metadata. Then what the offline check can't see.
import re, subprocess
OSS = "/home/claude/oss"
log = lambda d, *a: subprocess.run(["git", "-C", f"{OSS}/{d}", "log", *a], capture_output=True, text=True).stdout.strip().splitlines()
touch = log("llama-cpp-python-full.git", "-L", "/llama_adapter_lora_init(/,+3:llama_cpp/llama.py", "-s", "--format=%h %cs %s")
total = len(log("llama-cpp-python-full.git", "--format=%h"))
print(f"llama-cpp-python, whole history ({total:,} commits): {len(touch)} commits ever touched the adapter-loading lines, the last on {touch[0].split()[1]}")
print("  none of them mentions logs or verbose:", not any(re.search(r"log|verbose|quiet|suppress|stderr", t, re.I) for t in touch))
quiet = [t for t in log("llama-cpp-python-full.git", "-i", "-E", "--grep=suppress|quiet|verbose", "--format=%h %cs %s") if re.search(r"suppress|quiet|verbose", t, re.I)]
print(f"  {len(quiet)} commits about quiet logs or verbose; the closest:")
for t in quiet:
    if re.search(r"suppress all logs|verbose=False", t, re.I): print(f"    {t[:110]}")
print("  → the 2024 fix made verbose=False quiet in general, but the adapter-loading lines (there since 2023) were never wrapped: not duplicate work")
g = log("llama.cpp-log.git", "-i", "-E", "--grep=gguf-py", "--format=%h %cs %s"); meta = [t for t in g if re.search(r"metadata|copy|field|array", t, re.I)]
print(f"\nllama.cpp since 2024 ({len(log('llama.cpp-log.git', '--format=%h')):,} commits): {len(g)} about gguf-py, {len(meta)} about metadata, copying, fields or arrays; the closest:")
for t in meta:
    if re.search(r"copying|copy fields|empty arrays", t, re.I): print(f"    {t[:110]}")
has = subprocess.run(["git", "-C", f"{OSS}/llama.cpp", "grep", "-c", "add_fields_from", "HEAD", "--", "gguf-py"], capture_output=True, text=True).stdout.strip()
print(f"  add_fields_from in gguf-py today: {'yes' if has else 'no'}; the empty-array fix of 8 Dec is why the copy can trust an empty array's sub-type, so the test now includes one")
cmds = re.findall(r"^gh (?:issue|pr|search)[^\n]*", subprocess.run(["git", "-C", f"{OSS}/llama.cpp", "show", "HEAD:AGENTS.md"], capture_output=True, text=True).stdout, re.M)
print(f"\nwhat history can't show: open issues, open pull requests and claims like “I'm working on it”. llama.cpp's AGENTS.md lists {len(cmds)} searches for that, to run on GitHub before posting:")
for c in cmds: print("   ", c)
