# Purpose: logging in without the agent ever seeing a password. A person logs in once; only the browser's state (cookies) is kept. The agent works with that, recognises when it isn't enough, and hands over instead of trying to get round a check.
import json, os, tempfile, time
from webshop import Shop, browser
s = Shop(); F = os.path.join(tempfile.mkdtemp(), "state.json")
def needs_a_person(p):                                                        # looks at the page after every step
    if p.locator("input[type=password]").count(): return "a login is asked for"
    if p.locator("iframe[src*=captcha], [class*=captcha], [id*=captcha]").count() or p.get_by_text("not a robot").count(): return "a check whether it's a human"
    if p.get_by_role("button", name="Order with payment").count(): return "a payment"
def agent(state=None, path="/login"): pw, b, p = browser(**({"storage_state": state} if state else {})); p.goto(s.url + path); why = needs_a_person(p); t = p.locator("h1 + *").first.inner_text().split("\n")[0]; b.close(); pw.stop(); return f"stops and calls a person: {why}" if why else f"goes on, the page says: {t!r}"
print("without a login:       ", agent())
pw, b, p = browser(); p.goto(s.url + "/login"); p.get_by_label("E-mail").fill("asha@example.com"); p.get_by_label("Password").fill("••••••••"); p.get_by_role("button", name="Log in").click(); p.context.storage_state(path=F); b.close(); pw.stop(); st = json.load(open(F))       # this part is done by a person, in a window the agent doesn't see
print("kept by the program:   ", [(c["name"], "for " + c["domain"]) for c in st["cookies"]], "| the password isn't in it:", "••" not in open(F).read())
print("with the kept state:   ", agent(F)); s.cart.append("KT-17"); print("before paying:         ", agent(F, "/cart")); st["cookies"] = []; json.dump(st, open(F, "w")); print("the session has expired:", agent(F))
