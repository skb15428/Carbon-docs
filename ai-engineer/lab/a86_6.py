# Purpose: the same question by browser and by interface: "how many KT-17 are in stock?" Measures time, bytes and tokens an agent has to read, and steps in which something can go wrong.
import json, statistics as st, time, urllib.request
import tiktoken
from webshop import Shop, browser
enc = tiktoken.get_encoding("o200k_base"); n = lambda t: len(enc.encode(t)); s = Shop(); pw, b, p = browser()
def by_browser(): t = time.time(); p.goto(s.url + "/slow"); a = p.locator("body").aria_snapshot(); p.get_by_role("button", name="Check stock").click(); p.wait_for_function("document.querySelector('#r').textContent"); c = p.locator("body").aria_snapshot(); return time.time() - t, n(a) + n(c), p.locator("#r").inner_text()
def by_api(): t = time.time(); r = urllib.request.urlopen(s.url + "/api/stock?i=KT-17").read().decode(); return time.time() - t, n(r), r
B, A = [by_browser() for _ in range(8)], [by_api() for _ in range(8)]; tb, ta = st.median(x[0] for x in B), st.median(x[0] for x in A)
print(f"{'':12} time     | tokens to read | model calls | answer\nbrowser      {tb * 1000:6.0f} ms | {B[0][1]:14} | {3:11} | {B[0][2]}\ninterface    {ta * 1000:6.1f} ms | {A[0][1]:14} | {1:11} | {A[0][2]}")
for name, ms, tok, calls, ok in (("browser", tb, B[0][1], 3, .97), ("interface", ta, A[0][1], 1, .999)): print(f"{name:9} 1,000 questions a day: {calls * 2.5 * 1000 / 3600:4.1f} hours of model time, ₹{1000 * calls * ((3000 + tok) * 80e-6 + 100 * 400e-6):6,.0f}, wrong or broken off ≈ {1000 * (1 - ok ** calls):.0f}   (assumed: 2.5 s and 3,000 tokens per call, {ok:.1%} per step)")
b.close(); pw.stop()
