# Purpose: step 4: working with maintainers. Each project's own rules, read from its files, turned into checks the two changes must pass before anyone sees them: title format, one focused change, a changelog line, an AI-use disclosure, the commit trailer, ASCII-only text. Then the drafts are written, ready for the person who will send them.
import os, re, subprocess
OSS, OUT = "/home/claude/oss", "/tmp/b36"
show = lambda d, f: subprocess.run(["git", "-C", f"{OSS}/{d}", "show", f"HEAD:{f}"], capture_output=True, text=True).stdout
lcp, lc_agents, lc_tpl = show("llama-cpp-python.git", "CONTRIBUTING.md"), show("llama.cpp", "AGENTS.md"), show("llama.cpp", ".github/pull_request_template.md")
rules = {"llama-cpp-python": [("search issues and PRs first", "search existing issues" in lcp), ("title as <tag>: <title>", "<tag>: <title>" in lcp), ("a CHANGELOG.md line", "CHANGELOG.md" in lcp), ("say how it was tested", "how it was tested" in lcp)],
         "llama.cpp": [("AI usage disclosure in the PR", "AI usage disclosure" in lc_tpl), ("Assisted-by: trailer, not Co-authored-by", "Assisted-by" in lc_agents), ("ASCII only in text", "ASCII" in lc_agents), ("no tiny one-off PRs", "busywork" in lc_agents), ("discuss new patterns first", "PAUSE" in lc_agents or "prior discussion" in lc_agents)]}
for p, rs in rules.items(): print(f"{p}'s own files ask for: " + "; ".join(r for r, found in rs if found) + f"  ({sum(f for _, f in rs)} of {len(rs)} found)")
patch = open(f"{OUT}/quiet-lora.patch").read(); note = open(f"{OUT}/DESIGN.md").read()
TITLE = "fix: keep llama.cpp quiet while loading a LoRA adapter when verbose=False"
PR = f"""{TITLE}

What: Llama(..., lora_path=..., verbose=False) printed llama.cpp's adapter log to stderr. Model loading is already wrapped in suppress_stdout_stderr(disable=verbose); adapter loading was not. This wraps llama_adapter_lora_init the same way.

Why: verbose=False should mean a quiet load, with or without an adapter. llama.cpp logs each "cannot use buft ..., fallback to CPU" line at error level, which the log callback still prints when verbose=False. Lowering that level in llama.cpp itself would be another fix, for another repo.

How tested: with a 0.6B Qwen3 GGUF and a 196-pair LoRA adapter on a CPU with AMX, stderr went from 196 lines to 0 with verbose=False; with verbose=True the full log still appears.

CHANGELOG (under ## [Unreleased]): - {TITLE} by @<your-handle> in #<number>

AI usage: the change and this text were drafted with an AI assistant; I reproduced the bug, read the diff and ran the checks myself.
"""
COMMIT = "gguf-py : add GGUFWriter.add_fields_from to copy key-value fields from a reader\n\nAssisted-by: Claude\n"
ISSUE = note + "\nAI usage disclosure: YES. An AI assistant drafted the code, the test and this note; I reviewed each line and ran the test suite and flake8.\n"
open(f"{OUT}/PR-llama-cpp-python.md", "w").write(PR); open(f"{OUT}/ISSUE-gguf-py.md", "w").write(ISSUE); open(f"{OUT}/COMMIT-gguf-py.txt", "w").write(COMMIT)
nonascii = lambda t: sorted({c for c in t if ord(c) > 127})
checks = [("llama-cpp-python", "title as <tag>: <title>", bool(re.match(r"^(feat|fix|chore|ci|docs|refactor)(\([\w-]+\))?: \S", TITLE))), ("llama-cpp-python", "one focused change (files in the patch)", patch.count("+++ ") == 1),
          ("llama-cpp-python", "a CHANGELOG line drafted", "CHANGELOG" in PR), ("llama-cpp-python", "says how it was tested, with numbers", bool(re.search(r"\d+ lines to 0", PR))),
          ("llama.cpp", "AI usage disclosure filled in", "AI usage disclosure: YES" in ISSUE), ("llama.cpp", "Assisted-by: trailer in the commit message", "Assisted-by:" in COMMIT and "Co-authored-by" not in COMMIT),
          ("llama.cpp", "ASCII only in the note and the commit message", not nonascii(ISSUE + COMMIT)), ("llama.cpp", "an issue first, no pull request yet (new pattern)", os.path.exists(f"{OUT}/ISSUE-gguf-py.md") and not os.path.exists(f"{OUT}/PR-gguf-py.md"))]
print()
for p, what, ok in checks: print(f"  {'pass' if ok else 'FAIL'}  {p:17} {what}")
print(f"\n{sum(c[2] for c in checks)} of {len(checks)} checks pass; drafts written: {', '.join(sorted(f for f in os.listdir(OUT) if f.endswith(('.md', '.txt'))))}")
print("nothing was opened, commented or pushed: sending them is the contributor's decision, under their own name")
