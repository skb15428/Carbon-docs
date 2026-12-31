# Purpose: step 5: showing it on a CV. One line per contribution, written from its facts and its real status, so the line never claims more than happened: drafted, opened, merged. Then the links a reviewer will open to check it.
FACTS = [{"repo": "llama-cpp-python", "kind": "fix", "what": "quiet LoRA adapter loading with verbose=False", "proof": "stderr 196 lines → 0, verbose=True unchanged", "size": "5 lines added, 4 removed, 1 file"},
         {"repo": "llama.cpp (gguf-py)", "kind": "feature", "what": "GGUFWriter.add_fields_from to copy a file's settings", "proof": "26 fields in one call; suite 14 → 15 tests passing; flake8 clean", "size": "22 lines added, 1 changed, a test, a design note"}]
VERB = {"drafted": "Prepared", "opened": "Opened", "in review": "Revised in review", "merged": "Contributed"}
def line(f, status, pr=None):                                                 # the wording follows the status; a number or link appears only once it exists
    tail = {"drafted": "(not yet submitted)", "opened": f"(PR {pr}, open)", "in review": f"(PR {pr}, in review)", "merged": f"(PR {pr}, merged)"}[status]
    return f"{VERB[status]} a {f['kind']} {'to' if status == 'merged' else 'for'} {f['repo']}: {f['what']}; {f['proof']} {tail}"
for f in FACTS:
    print(f"{f['repo']} ({f['size']}):")
    for s in ("drafted", "opened", "merged"): print(f"  {s:8} → {line(f, s, '#1234' if s != 'drafted' else None)}")
print("\ntoday both are 'drafted'; '#1234' stands for the number GitHub gives when it's opened")
print("what a reviewer of the CV will open: the PR link, the diff, the discussion, and whether a maintainer merged it")
print("in an interview: the bug or need, how you found it, what you checked first, and what the maintainers asked you to change")
