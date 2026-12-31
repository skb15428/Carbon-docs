# Purpose: step 1: picking the project to talk about. The four portfolio projects scored on what a deep dive needs (numbers, a comparison, a failure with a number, decisions of your own) and on fit with three kinds of role; the best pick for each role.
import re
from projects import ALL
ROLE = {"applied AI engineer": r"RAG|retriev|agent|eval|citation|LangGraph|MCP", "forward-deployed": r"customer|refund|support|desk|approval|manager|person", "ML and inference engineer": r"fine-tun|LoRA|quantiz|serv|load test|vLLM|llama\.cpp|GGUF"}
def fit(p):
    t = p["text"]; nums = len(p["nums"]); comp = len([r for r in p["rows"] if any(re.search(r"\d", c) for c in r[1:])]) >= 3 or bool(re.search(r"\bagainst\b|before|vs\b", t))
    fail = bool(re.search(r"\d", p["sec"].get("What didn't work", ""))); mine = len(re.findall(r"\b(replaced|instead|kept|chose|tuned|so it was|so the)\b", t, re.I))
    return {"numbers": nums, "comparison": comp, "failure with a number": fail, "own decisions": mine}
print(f"{'project':38}{'numbers':>8}{'compare':>9}{'failure#':>10}{'decisions':>10}  " + "  ".join(f"{r.split()[0]:>8}" for r in ROLE))
S = {}
for k, p in ALL.items():
    f = fit(p); roles = {r: len(re.findall(rx, p["text"], re.I)) for r, rx in ROLE.items()}
    S[k] = sum([f["numbers"] >= 20, f["comparison"], f["failure with a number"], f["own decisions"] >= 2]); S[k] = (S[k], roles)
    print(f"{p['name']:38}{f['numbers']:8}{'yes' if f['comparison'] else 'no':>9}{'yes' if f['failure with a number'] else 'no':>10}{f['own decisions']:10}  " + "  ".join(f"{roles[r]:8}" for r in ROLE) + f"   depth {S[k][0]} of 4")
for r in ROLE:
    best = max(ALL, key=lambda k: (S[k][0], S[k][1][r])); print(f"for {r} roles: {ALL[best]['name']} (depth {S[best][0]} of 4, {S[best][1][r]} words on the role's themes)")
print("a deep dive can take a whole hour of questions: pick the project with the most numbers, a real comparison and a failure you can explain")
