# Purpose: telling people that it's AI, in two ways: in words for people, and as a signed label for machines. What happens to the label if somebody changes the picture, or simply cuts the label off?
import hashlib, hmac, json, re
KEY = b"the shop's signing key"
def label(data, who="Kaveri Home", tool="image model"): c = dict(claim="made with AI", by=who, tool=tool, day="2026-12-28", hash=hashlib.sha256(data).hexdigest()); c["sig"] = hmac.new(KEY, json.dumps(c, sort_keys=True).encode(), hashlib.sha256).hexdigest(); return c
def verify(data, c):
    if c is None: return "no label: says nothing at all (neither real nor AI)"
    d = {k: v for k, v in c.items() if k != "sig"}
    if hmac.new(KEY, json.dumps(d, sort_keys=True).encode(), hashlib.sha256).hexdigest() != c["sig"]: return "label is forged"
    return "label is right: made with AI, unchanged" if d["hash"] == hashlib.sha256(data).hexdigest() else "label is real, but the picture was changed afterwards"
FIRST = {"Hi! I'm Kaya. How can I help?": False, "Hi, I'm Kaya, the shop's AI assistant. A person takes over if you write “person”.": True, "You are talking to our service team.": False}
def says_so(t): return bool(re.search(r"\b(AI|artificial|bot|automated|virtual assistant)\b", t))
if __name__ == "__main__":
    img = b"pixels of the kettle picture"; c = label(img); print("untouched         :", verify(img, c)); print("one pixel changed :", verify(img + b"!", c)); print("name forged       :", verify(img, dict(c, by="BBC"))); print("label cut off     :", verify(img, None)); print("\nfirst sentence of the chat:"); [print(f"   {'✓' if says_so(t) else '✗'} {t}") for t in FIRST]; assert all(says_so(t) == ok for t, ok in FIRST.items())
    print("\nduty in the EU since 2 August 2026: say that it's AI, unless it's obvious; label fakes of real people. In India since February 2026: synthetic media have to be labelled")
