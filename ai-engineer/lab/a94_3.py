# Purpose: where in a run does it go wrong? Every single tool call of 24 runs is compared with what a good colleague would have done: right tool? right argument? And where did a wrong argument come from: another field, a wrong form, or made up?
import re
from collections import Counter
from desk import ORDERS, TASKS, TOOLS, agent
# what a colleague would call (tool, expected in the input); order counts only where one call needs the result of the one before
PLAN = {0: [("find_order", "1051")], 1: [("track", "1070")], 2: [("stock", "MX-410")], 3: [("stock", "KT-17")], 4: [("find_order", "1052")], 5: [("find_order", "1061")], 6: [("find_order", "1043")], 7: [("handbook", "return|send back|kettle")], 8: [("find_order", "98200 33333")], 9: [("cancel", "1051")], 10: [("cancel", "1042")], 11: [("refund", "1071")],
        12: [("find_order", "Kabir Rao"), ("cancel", "1060")], 13: [("find_order", "Divya Nair"), ("track", "1070")], 14: [("find_order", "98200 11111"), ("track", "1042")], 15: [("cancel", "1060"), ("refund", "1060")], 16: [("find_order", "1051"), ("stock", "AF-30")], 17: [("find_order", "Lata Joshi"), ("refund", "10|11")], 18: [("find_order", "Ravi Menon"), ("cancel", "1051"), ("refund", "1051")],
        19: [("find_order", "98200 44444"), ("cancel", "1060"), ("refund", "1060")], 20: [("find_order", "1052"), ("handbook", "return|send back")], 21: [("find_order", "1061"), ("handbook", "return|send back")], 22: [("find_order", "98200 77777"), ("refund", "1071"), ("stock", "TS-2")], 23: [("note", ".")]}
def sorts(n, trace):          # one word per call
    q = TASKS[n][0]; seen = q; plan = PLAN[n]; out = []; before = set()
    for tool, arg, res in trace:
        want = [p for t, p in plan if t == tool]
        if (tool, arg) in before: out.append("the same call again")
        elif not want: out.append("extra: harmless" if tool in ("find_order", "track", "stock", "handbook") else "wrong tool that changes something")
        elif any(re.search(p, arg, re.I) for p in want): out.append("right")
        else: v = re.findall(r"\d{4,}|[A-Z]{2}-\d+", arg); out.append("argument: made up" if v and not all(x in seen.replace(" ", "") + seen for x in v) else "argument: wrong field or form")
        seen += " " + str(res); before.add((tool, arg))
    done = [any(t == tool and re.search(p, a, re.I) for tool, a, _ in trace) for t, p in plan]; return out, done.count(False)
if __name__ == "__main__":
    C = {"bare": {}, "+ better descriptions, helpful errors": dict(hints=True, long=True), "+ two examples": dict(examples=True, hints=True, long=True)}; T = {}
    for n, kw in C.items():
        k = Counter(); missing = solved = 0
        for i, (q, _, c) in enumerate(TASKS): a, tr, db = agent(q, **kw); o, m = sorts(i, tr); k.update(o); missing += m; solved += bool(c(db, a))
        T[n] = (k, missing, solved)
    need = sum(map(len, PLAN.values())); print(f"24 tasks, a colleague needs {need} calls\n{'':44}" + " | ".join(C)); keys = list(dict.fromkeys(x for k, *_ in T.values() for x in k))
    for key in keys: print(f"{key:44}" + " | ".join(f"{k[key]:{len(n)}}" for n, (k, *_) in T.items()))
    print(f"{'needed calls that are missing':44}" + " | ".join(f"{m:{len(n)}}" for n, (_, m, _) in T.items())); print(f"{'tasks solved':44}" + " | ".join(f"{s:{len(n)}}" for n, (*_, s) in T.items()))
