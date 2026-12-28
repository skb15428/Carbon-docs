# Purpose: six wishes in one message. How many does the tiny agent do if it has to keep them in its head, and how many with a to-do list that the program keeps and shows after every step?
import json, re
import desk
from desk import TOOLS, chat, refunds, rules, schema, shown, status, world
WISH = [("cancel order 1060", lambda db, tr: status(db, 1060) == "cancelled"), ("tell me where the parcel 1070 is", lambda db, tr: any(t == "track" and "1070" in str(i) for t, i, _ in tr)), ("how many KT-17 are in stock", lambda db, tr: any(t == "stock" and "17" in str(i) for t, i, _ in tr)),
        ("pay back order 1071", lambda db, tr: refunds(db).count(1071) == 1), ("what did order 1052 cost", lambda db, tr: any(t == "find_order" and "1052" in str(i) for t, i, _ in tr)), ("leave a note that the driver was rude", lambda db, tr: db.execute("select count(*) from notes").fetchone()[0] > 0)]
ORDERS6 = [(0, 1, 2, 3, 4, 5), (3, 5, 1, 0, 2, 4), (4, 2, 5, 1, 3, 0), (5, 4, 3, 2, 1, 0)]                      # the same six wishes in four different orders
def run(order, todo, limit=14):
    desk.HINTS = desk.LONG = True; db = world(); W = [WISH[i] for i in order]; tools = tuple(TOOLS)
    m = [{"role": "system", "content": rules(tools)}] + shown(False) + [{"role": "user", "content": "Please do all of this: " + "; ".join(w for w, _ in W) + "."}]; tr = []
    for _ in range(limit):
        a = json.loads(t) if (t := chat(m, max_tokens=120, response_format=schema(tools))).strip().endswith("}") else {"tool": "answer", "input": ""}; m.append({"role": "assistant", "content": json.dumps(a)})
        if a["tool"] == "answer":
            left = [w for w, ok in W if not ok(db, tr)]
            if not (todo and left): break
            m.append({"role": "user", "content": "Not finished yet. Next open item: " + left[0]}); tr.append(("answer", "", "")); continue
        out = TOOLS[a["tool"]][0](db, a["input"]); tr.append((a["tool"], a["input"], out)); left = [w for w, ok in W if not ok(db, tr)]
        m.append({"role": "user", "content": f"Result of {a['tool']}: {out}" + ("\n\nTo-do list:\n" + "\n".join(f"[{' ' if w in left else 'x'}] {w}" for w, _ in W) + (f"\nNext: {left[0]}" if left else "\nAll done: use answer.") if todo else "")})
        if todo and not left: break
    return [ok(db, tr) for _, ok in W], tr
if __name__ == "__main__":
    for name, todo in (("in its head", False), ("with a to-do list", True)):
        R = [run(o, todo) for o in ORDERS6]; print(f"{name:18} done: {', '.join(f'{sum(d)} of 6' for d, _ in R)}   = {sum(sum(d) for d, _ in R)} of 24 | tool calls {sum(len(t) for _, t in R) / 4:.1f} per run")
        print("   by place in the list:", " ".join(f"{sum(d[i] for d, _ in R)}/4" for i in range(6)), "| first run:", " → ".join(t for t, *_ in R[0][1]))
