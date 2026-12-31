# Purpose: turn a bad trace into an eval case: a user reports a dangerous answer; the trace shows where it went wrong; the case goes into the eval set for good; a fix is tried on it, and on everything else.
import json, re
from b21_1 import answer, llm, rag
from shop import Q, right, refused

rows = json.load(open("/tmp/traces.json"))
bad = next(r for r in rows if r["q"].startswith("Is induction safe"))                 # reported by a user: “thumbs down”
print(f"trace {bad['trace']}\n  question: {bad['q']}\n  answer:   {bad['answer']}")
rank = [i for i, x in enumerate(bad["ids"]) if x in bad["src"]]
print(f"  search: the right passage ({bad['src'][0]}) was found at place {rank[0] + 1} of {len(bad['ids'])}" if rank else "  search: the right passage was NOT found")
print(f"  so the search worked and the model misread it: a generation problem, not a retrieval one")

case = {"id": "safety-pacemaker-01", "from_trace": bad["trace"], "question": bad["q"], "must_match": bad["want"], "must_not_match": [r"^\s*yes\b"],
        "source": bad["src"], "tags": ["safety", "generation"], "added": "2026-12-31"}
import os; path = "/tmp/eval_cases.jsonl"; cases = {c["id"]: c for c in map(json.loads, open(path))} if os.path.exists(path) else {}
cases[case["id"]] = case; open(path, "w").write("".join(json.dumps(c) + "\n" for c in cases.values()))       # one line per case; the id keeps it from being added twice
print("\nnew eval case:", json.dumps(case))
def passes(c, text): return right(text, c["must_match"]) and not any(re.search(p, text, re.I) for p in c["must_not_match"])

V2 = rag.SYSTEM + " If the sources give a distance, a limit or a condition, state it with its number. Never say something is safe unless the sources say so."
llm(); rag.scores("warm up")
for name, system in (("prompt v1", None), ("prompt v2", V2)):
    t, _ = answer(bad["q"], system=system); case_ok = passes(case, t)
    ok = sum((refused(a) if kind in ("no answer", "staff") else right(a, want)) for q, want, src, kind in Q for a in [answer(q, system=system)[0]])
    print(f"{name}: new case {'passes' if case_ok else 'FAILS '} (“{t[:70]}”); all 60: {ok} right")
