# Purpose: step 3: what happens when a tool says no? Three ways: stop at the first error, send the error back to the model, send it back with a hint of what to do instead. The same 24 tasks.
import desk
from b13_2 import run
if __name__ == "__main__":
    for name, kw in (("stop at the first error", dict(send_errors=False)), ("send the error back", {}), ("send it back with a hint", dict(hints=True))):
        R = [run(t, **kw) for t, n, c in desk.TASKS]; ok = [bool(c(db, a)) for (t, n, c), (a, s, db, m) in zip(desk.TASKS, R)]; e = sum(o.startswith("error") for a, s, db, m in R for _, o in s); print(f"{name:26} {sum(ok):2} of 24 done   errors met: {e:2}   tool calls: {sum(len(s) for a, s, db, m in R)}")
    a, s, db, m = run("I'm Kabir Rao. Cancel my order.", hints=True); print("\nwith a hint, one task:"); [print(f"   {c['tool']}({c['args']}) → {o[:90]}") for c, o in s]; print(f"   answer: {a}")
