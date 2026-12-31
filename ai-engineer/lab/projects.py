# projects.py: the four portfolio projects of builds B33 to B36 as data for build B39: each write-up's sections (problem, data, design, what didn't work, next), its tables as rows, and every number in it with the words around it. Reads the write-ups from the writeups folder next to this file.
import os, re
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "writeups")
NAMES = {"b33": "RAG over the System Design pages", "b34": "Refund-desk agent with guardrails", "b35": "Fine-tuned 0.6B reader", "b36": "Open-source fix for llama-cpp-python"}
def load(key):
    t = open(f"{HERE}/{key}.md").read(); sec = dict(re.findall(r"\*\*([\w’' ]+)\.\*\*\s*(.+)", t))
    if key == "b36":                                                          # the PR text has What / Why / How tested instead of the write-up's sections
        sec = {"Problem": re.search(r"What: (.+)", t)[1], "Design": re.search(r"This wraps (.+)", t)[0], "What didn't work": re.search(r"Lowering (.+)", t)[0], "Next": "open the pull request, after searching open issues and PRs", "Result": re.search(r"How tested: (.+)", t)[1]}
    rows = [[c.strip() for c in r.strip("|").split("|")] for r in re.findall(r"^\|(?!-)(.+)\|$", t, re.M)]
    nums = [(m.group(0), t[max(0, m.start() - 40):m.end() + 20].replace("\n", " ")) for m in re.finditer(r"₹?\d[\d,.]*\s?(%|ms|s|MB|GB|×)?", t)]
    sec = {k.replace("’", "'"): v for k, v in sec.items()}
    return {"name": NAMES[key], "text": t, "sec": sec, "rows": rows, "nums": nums}
ALL = {k: load(k) for k in NAMES}
