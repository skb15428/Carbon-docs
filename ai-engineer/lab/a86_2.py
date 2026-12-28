# Purpose: the shop is rebuilt every few weeks. Which way of naming "the Buy button of the kettle" still finds the right one afterwards? Six ways, six changes to the page, really clicked.
from webshop import Shop, browser
s = Shop(); pw, b, p = browser(); p.set_default_timeout(1200)
WAYS = {"position on the screen (x, y)": lambda: p.mouse.click(X, Y), "CSS: third box, first button": lambda: p.locator("body > div:nth-of-type(2) > button:nth-of-type(1)").click(), "XPath copied from the browser": lambda: p.locator("xpath=/html/body/div[2]/button[1]").click(), "text “Buy”, the 2nd": lambda: p.get_by_text("Buy", exact=True).nth(1).click(), "role + name, inside the kettle’s box": lambda: p.get_by_role("group", name="Kettle").get_by_role("button", name="Buy").click(), "test id": lambda: p.get_by_test_id("buy-KT-17").click()}
CHANGES = {"nothing changed": "", "a banner at the top": "document.querySelector('h1').insertAdjacentHTML('beforebegin', '<div style=\"height:90px;background:#fdd\">Diwali sale!</div>')", "sorted differently": "const c = [...document.querySelectorAll('.card')]; c[0].before(c[4])", "new design (other classes, more nesting)": "document.querySelectorAll('.card').forEach(c => { const w = document.createElement('section'); c.before(w); w.append(c); c.className = 'tile-x9f' })", "“Buy” is now “Add to basket”": "document.querySelectorAll('.card button').forEach(b => { if (b.textContent == 'Buy') b.textContent = 'Add to basket' })", "narrow window (phone)": "PHONE"}
def fresh(): p.goto(s.url); p.get_by_role("button", name="Only necessary ones").click(); p.evaluate("['MX-210','KT-17','AF-30','RC-18','IC-80','TS-2'].forEach((c, i) => document.querySelectorAll('.card')[i].querySelector('button').dataset.testid = 'buy-' + c)")
p.set_viewport_size({"width": 1280, "height": 800}); fresh(); q = p.get_by_role("group", name="Kettle").get_by_role("button", name="Buy").bounding_box(); X, Y = q["x"] + q["width"] / 2, q["y"] + q["height"] / 2
print(f"{'':38}" + " | ".join(f"{i}" for i in range(1, 7)) + "   (✓ kettle, ✗ wrong product, · nothing found)"); 
for name, click in WAYS.items():
    row = []
    for how in CHANGES.values():
        p.set_viewport_size({"width": 420, "height": 800} if how == "PHONE" else {"width": 1280, "height": 800}); fresh(); s.cart.clear(); how in ("", "PHONE") or p.evaluate(how)
        try: click(); p.wait_for_timeout(120)
        except Exception: pass
        row.append("✓" if s.cart == ["KT-17"] else "✗" if s.cart else "·")
    print(f"{name:38}" + " | ".join(row) + f"   {row.count('✓')} of 6")
print("\nchanges: " + "; ".join(f"{i} {k}" for i, k in enumerate(CHANGES, 1))); b.close(); pw.stop()
