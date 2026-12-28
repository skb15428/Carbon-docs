# Purpose: the main model is down, another one takes over with the same prompt. Does it do the job? Main model and stand-in on the 60 tasks of the shop, by kind of question. Real answers of two versions of the small model (from page 109).
import lab
from a109_6 import tasks
from collections import Counter
def by_task(file, seed):
    from evalset import ITEMS, run; from rag import answer, search; import a109_6; keep = {}
    f, old = lab.chat, lab._c.get("llm"); lab.chat = (lambda m, *a, **k: f(m, *a, **{**k, "seed": seed})) if seed else f
    R = run("v2 + “only from the sources”") if not seed else run(lambda q: answer(q, search(q, 4))); lab.chat = f; return R
if __name__ == "__main__":
    A, B = by_task("q4", 0), by_task("q3", 3); kinds = list(dict.fromkeys(r["kind"] for r in A)); n = Counter(r["kind"] for r in A); print("kind of question  | main model | stand-in, same prompt"); [print(f"{k:17} | {sum(r['ok'] for r in A if r['kind'] == k):4} of {n[k]:2} | {sum(r['ok'] for r in B if r['kind'] == k):4} of {n[k]:2}") for k in kinds]
    print(f"together          | {sum(r['ok'] for r in A):4} of 60 | {sum(r['ok'] for r in B):4} of 60"); w = [(a, b) for a, b in zip(A, B) if a["ok"] and not b["ok"]]; g = sum(b["ok"] and not a["ok"] for a, b in zip(A, B)); print(f"{len(w)} right → wrong, {g} wrong → right. For example:\n  question: {w[0][0]['q']}\n  main:     {w[0][0]['answer'][:110]!r}\n  stand-in: {w[0][1]['answer'][:110]!r}")
