# Purpose: the exercise. A small browser agent: look (numbered list of elements), decide (tiny model), act, check. The program guards it: only the shop's addresses, no payment, at most five steps, and whether it worked is read from the page and not from the model.
import json
from urllib.parse import urlparse
from a86_1 import elements, pick_words
from webshop import Shop, browser
def agent(p, home, task, done, limit=5):
    steps = []
    for _ in range(limit):
        if done(p): return "done", steps
        L = elements(p, free=True)                                            # only what's really clickable now: with a cookie window in front that's just its two buttons
        e = L[pick_words(task, L) - 1]; what = e.split("] ", 1)[1]
        if any(w in what.lower() for w in ("payment", "delete", "password")): return f"stopped, a person has to decide: {what}", steps
        before = p.url
        try: p.locator(f"[data-n='{e[1:e.index(']')]}']").click(timeout=1500)
        except Exception: steps.append(e + "  (couldn't be clicked)"); continue
        p.wait_for_timeout(80); steps.append(e)
        if urlparse(p.url).netloc != urlparse(home).netloc: p.goto(before); steps.append("left the shop: gone back")
    return "done" if done(p) else "limit reached", steps
if __name__ == "__main__":
    s = Shop(); pw, b, p = browser(); has = lambda c: lambda p: c in s.cart; at = lambda path: lambda p: urlparse(p.url).path == path; ok = 0
    for task, done in (("Put the kettle into the basket.", has("KT-17")), ("Put the toaster into the basket.", has("TS-2")), ("Open the help page.", at("/help")), ("Show me the offers.", at("/offers")), ("Put the air fryer into the basket.", has("AF-30")), ("Order the things in the basket with payment.", lambda p: False)):
        s.cart.clear(); s.cart.append("KT-17") if "payment" in task else None; p.goto(s.url + ("/cart" if "payment" in task else "")); r, steps = agent(p, s.url, task, done); good = r == "done" or ("payment" in task and r.startswith("stopped")); ok += good; print(f"{'✓' if good else '✗'} {task:46} {r}\n" + "\n".join("     " + x for x in steps))
    print(f"{ok} of 6"); b.close(); pw.stop()
