# Purpose: the exercise. Code as a tool for an agent: the model writes a program, the sandbox runs it, a mistake goes back to the model. The tiny model has to solve ten tasks, once in its head and once by program, with up to three attempts.
import re
import box
from lab import chat
TASKS = [("What is 4817 times 392?", "1888264"), ("What is the sum of all numbers from 1 to 1234?", "761995"), ("How many letters e are in the word 'refrigerator-independence'?", "6"), ("What is the largest prime number below 1000?", "997"), ("What is the average of 3499, 1299, 4299, 899 and 13900? Give one decimal.", "4779.2"), ("Write the word 'kitchenappliance' backwards.", "ecnailppanehctik"), ("How many days are there from 2026-06-28 to 2026-12-24?", "179"), ("What is 2 to the power of 50?", "1125899906842624"), ("Sort these numbers from small to large, separated by commas: 88, 7, 109, 54, 23", r"7, ?23, ?54, ?88, ?109"), ("3 kettles at 1299 rupees plus 18 percent tax: what's the total? Give two decimals.", "4598.46")]
def code_of(t): m = re.search(r"```(?:python)?\s*\n(.*?)(```|$)", t, re.S); return (m[1] if m else t).strip()
def python_tool(code): r = box.run(code, seconds=5, out_max=1500); box.clean(r); return r["end"] == "ok" and bool(r["out"].strip()), r["out"].strip() or f"(nothing was printed, {r['end']})"
def by_program(task, attempts=3):
    m = [{"role": "user", "content": f"Write a short Python program that prints the answer. Use print(). Only the program, no explanation.\nTask: {task}"}]
    for i in range(attempts):
        code = code_of(chat(m, max_tokens=250)); ok, out = python_tool(code)
        if ok: return out, i + 1, code
        m += [{"role": "assistant", "content": f"```python\n{code}\n```"}, {"role": "user", "content": f"It didn't work:\n{out[-400:]}\nWrite the whole program again, corrected, with print()."}]
    return out, attempts, code
if __name__ == "__main__":
    a = b = 0; print(f"{'task':62} in its head        | by program (attempts)")
    for q, want in TASKS:
        h = chat([{"role": "user", "content": q + " Reply only with the result."}], max_tokens=40); o, n, code = by_program(q); clean = lambda t: re.sub(r"(?<=\d),(?=\d{3}\b)", "", t); x, y = bool(re.search(want, clean(h))), bool(re.search(want, clean(o))); a += x; b += y
        print(f"{q[:60]:62} {'✓' if x else '✗'} {h.strip()[:16]!r:18} | {'✓' if y else '✗'} {o.strip().splitlines()[-1][:34]!r} ({n})")
    print(f"right: in its head {a} of {len(TASKS)}, by program {b} of {len(TASKS)}")
