# Purpose: step 2: a first small fix, for a real bug met in build B35. llama-cpp-python keeps llama.cpp's log quiet with verbose=False while it loads a model, but not while it loads a LoRA adapter. Reproduce it, fix it in a patched copy, check the fix both ways, and write the patch against the project's current code.
import difflib, os, re, shutil, subprocess, sys
import llama_cpp
OSS, OUT, M = "/home/claude/oss", "/tmp/b36", os.environ.get("LAB_MODELS", "/home/claude/models")
OLD = '''            self._lora_adapter = llama_cpp.llama_adapter_lora_init(
                self._model.model,
                self.lora_path.encode("utf-8"),
            )'''
NEW = '''            with suppress_stdout_stderr(disable=self.verbose):
                self._lora_adapter = llama_cpp.llama_adapter_lora_init(
                    self._model.model,
                    self.lora_path.encode("utf-8"),
                )'''
RUN = "from llama_cpp import Llama; import sys; Llama(sys.argv[1], lora_path=sys.argv[2] or None, verbose=sys.argv[3] == '1', n_ctx=256)"
def lines(lora, verbose, path=None):                                          # how many lines reach stderr while the model loads
    env = dict(os.environ, PYTHONPATH=path) if path else None
    r = subprocess.run([sys.executable, "-c", RUN, f"{M}/qwen3-0.6b-q4.gguf", lora, "1" if verbose else "0"], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr[-300:]; return len(r.stderr.splitlines()), r.stderr.splitlines()[:1]
A = f"{M}/refund-adapter.gguf"
n0, _ = lines("", False); n1, first = lines(A, False)
print(f"installed llama-cpp-python {llama_cpp.__version__}, verbose=False:\n  model alone: {n0} lines on stderr\n  model + LoRA adapter: {n1} lines, e.g. {first[0][:90]!r}")
LEVELS = """import ctypes, collections, sys, llama_cpp
seen = collections.Counter()
@llama_cpp.llama_log_callback
def cb(level, text, ud): seen[level] += b"lora for" in text
llama_cpp.llama_log_set(cb, ctypes.c_void_p(0))
llama_cpp.Llama(sys.argv[1], lora_path=sys.argv[2], verbose=False, n_ctx=256); print(seen[3], seen[1])"""
err, info = subprocess.run([sys.executable, "-c", LEVELS, f"{M}/qwen3-0.6b-q4.gguf", A], capture_output=True, text=True).stdout.split()[-2:]
print(f"  why: llama.cpp sends {err} adapter lines at its error level (“cannot use buft 'AMX', fallback to CPU”) and {info} at info; verbose=False hides info but lets errors through, and only the model load is wrapped in suppress_stdout_stderr")
os.makedirs(OUT, exist_ok=True); P = f"{OUT}/patched"; shutil.rmtree(P, ignore_errors=True); shutil.copytree(os.path.dirname(llama_cpp.__file__), f"{P}/llama_cpp")
src = open(f"{P}/llama_cpp/llama.py").read(); assert src.count(OLD) == 1; open(f"{P}/llama_cpp/llama.py", "w").write(src.replace(OLD, NEW))
m, _ = lines(A, False, P); v, _ = lines(A, True, P)
print(f"with the fix (a patched copy of the package):\n  model + adapter, verbose=False: {m} lines\n  model + adapter, verbose=True: {v} lines (the log still shows when you ask for it)")
head = subprocess.run(["git", "-C", f"{OSS}/llama-cpp-python.git", "show", "HEAD:llama_cpp/llama.py"], capture_output=True, text=True).stdout
commit = subprocess.run(["git", "-C", f"{OSS}/llama-cpp-python.git", "log", "-1", "--format=%h %cs"], capture_output=True, text=True).stdout.strip()
assert head.count(OLD) == 1, "the code moved: read it again before patching"
diff = list(difflib.unified_diff(head.splitlines(True), head.replace(OLD, NEW).splitlines(True), "a/llama_cpp/llama.py", "b/llama_cpp/llama.py", n=2))
open(f"{OUT}/quiet-lora.patch", "w").writelines(diff)
print(f"\nthe patch against the project's main branch ({commit}): {sum(l.startswith('+') and not l.startswith('+++') for l in diff)} lines added, {sum(l.startswith('-') and not l.startswith('---') for l in diff)} removed, 1 file")
print("".join(diff[2:]).rstrip())
