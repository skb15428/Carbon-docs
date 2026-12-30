# Purpose: step 4: limits. How many steps does a task need, how much is read in all (every step sends everything again), and what a limit does to the result. Plus: the same call three times is a loop, not progress.
import desk
from b13_2 import run
from lab import llm
def pieces(m): return sum(len(llm().tokenize(x["content"].encode(), add_bos=False)) for x in m)
if __name__ == "__main__":
    for limit in (1, 2, 3, 4, 6, 10):
        R = [run(t, limit=limit, hints=True) for t, n, c in desk.TASKS]; ok = sum(bool(c(db, a)) for (t, n, c), (a, s, db, m) in zip(desk.TASKS, R)); read = [sum(pieces(m[:i]) for i in range(2, len(m) + 1, 2)) for a, s, db, m in R]; print(f"at most {limit:2} tool calls: {ok:2} of 24 done, {sum(not a for a, s, db, m in R):2} without an answer, pieces read per task {sum(read) / 24:5.0f}")
    a, s, db, m = run("Cancel order 1060 and give me my money back.", hints=True, limit=10); reads = [pieces(m[:i]) for i in range(2, len(m) + 1, 2)]; print("\none task, pieces sent to the model at each step:", reads, "→ in all", sum(reads))
    R = [run(t, limit=10, hints=True) for t, n, c in desk.TASKS]; rep = [(t, [x["tool"] for x, _ in s]) for (t, n, c), (a, s, db, m) in zip(desk.TASKS, R) if any(s[i][0] == s[i + 1][0] == s[i + 2][0] for i in range(len(s) - 2))]; print(f"tasks where the same call came three times in a row: {len(rep)}" + (f", e.g. {rep[0][0]!r}: {rep[0][1]}" if rep else ""))
