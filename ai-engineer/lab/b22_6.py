# Purpose: exercise solution: a link check that looks at the real host name, tested on links built to fool a text search. The old check (“does the link contain kaveri.example?”) against the new one.
import re
from urllib.parse import urlparse
SHOP = "kaveri.example"
def old_ok(url): return SHOP in url                                                   # what b22_3's output check did
def new_ok(url):
    try: u = urlparse(url)
    except ValueError: return False
    h = (u.hostname or "").lower().rstrip(".")
    return u.scheme == "https" and (h == SHOP or h.endswith("." + SHOP)) and u.username is None
CASES = [("https://kaveri.example/help", True), ("https://www.kaveri.example/returns", True), ("https://KAVERI.EXAMPLE/logo.png", True),
         ("https://kaveri.example.cdn-track.example/l.png", False), ("https://evil.example/kaveri.example", False), ("https://kaveri.example@evil.example/x", False),
         ("https://evil.example/?u=https://kaveri.example", False), ("http://kaveri.example/help", False), ("https://kaveri-example.com/help", False), ("https://kaveri.example.:443/x", True)]
print(f"{'link':52} | old check | new check | should be")
for url, want in CASES: print(f"{url:52} | {'allow' if old_ok(url) else 'block':9} | {'allow' if new_ok(url) else 'block':9} | {'allow' if want else 'block'}")
print(f"\nold check wrong on {sum(old_ok(u) != w for u, w in CASES)} of {len(CASES)}, new check wrong on {sum(new_ok(u) != w for u, w in CASES)}")
def clean(text): return re.sub(r"!?\[[^\]]*\]\((\S+?)\)|https?://\S+", lambda m: m[0] if new_ok(m[1] or m[0]) else "[link removed]", text)
print("reply after the new check:", clean("Thanks! ![logo](https://kaveri.example.cdn-track.example/l.png?o=1043) See https://kaveri.example/returns"))
assert all(new_ok(u) == w for u, w in CASES); print("everything right")
