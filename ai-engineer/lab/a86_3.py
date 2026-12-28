# Purpose: Playwright, the four things you need: go there, find, act, wait. The page answers only after 0.9 seconds: whoever reads at once reads nothing. And what does "click" check before it clicks?
import time
from playwright.sync_api import expect
from webshop import Shop, browser
s = Shop(); pw, b, p = browser(); p.set_default_timeout(1500)
def read_at_once(): return p.locator("#r").inner_text()
def fixed_pause(sec): p.wait_for_timeout(sec * 1000); return p.locator("#r").inner_text()
def wait_for_text(): expect(p.locator("#r")).to_contain_text("in stock"); return p.locator("#r").inner_text()
print(f"{'after the click on “Check stock”':34} read      | seconds")
for name, f in (("read at once", read_at_once), ("fixed pause of 0.5 s", lambda: fixed_pause(.5)), ("fixed pause of 3 s", lambda: fixed_pause(3)), ("wait for what should appear", wait_for_text)):
    p.goto(s.url + "/slow"); p.get_by_role("button", name="Check stock").click(); t = time.time(); r = f(); print(f"{name:34} {r.replace(' in stock', '') or 'nothing':9} | {time.time() - t:.2f}")
print("\nbefore every click Playwright checks: is it there, visible, standing still, not covered, not switched off?"); p.goto(s.url)
def attempt(what, f):
    try: f(); print(f"  {what}: done")
    except Exception as e: m = str(e); print(f"  {what}: " + ("covered by something else (the cookie banner)" if "intercepts pointer events" in m else m.split("\n")[0][:90]))
buy = p.get_by_role("group", name="Mixer").get_by_role("button", name="Buy"); attempt("click “Buy” while the cookie banner lies over it", lambda: buy.click()); attempt("close the banner: “Only necessary ones”", lambda: p.get_by_role("button", name="Only necessary ones").click()); attempt("click “Buy” again", lambda: buy.click()); print("  basket:", s.cart); b.close(); pw.stop()
