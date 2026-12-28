# Purpose: is it worth it? What a cache saves and what wrong answers cost. An answer costs ₹0.141, a wrong one leads now and then to a call to the service desk (₹25). Exact comparison and comparison by meaning, with the numbers measured before.
def month(n, hit, wrong, look, cost=.141, call=25., share=.3, store=1500.):          # hit: share of all questions answered from the cache; wrong: of these, wrong; share: how often a wrong one leads to a call
    save = n * hit * cost; return save, n * look, n * hit * wrong * share * call, save - n * look - n * hit * wrong * share * call - store
if __name__ == "__main__":
    n = 300_000; print("300,000 questions a month, ₹ per month\nway                                       | saved  | looking up | wrong answers | left over")
    for m, h, w, l in (("tidied up, word for word", .30, 0., .00001), ("by meaning, 5% of the hits wrong", .45, .05, .0008), ("by meaning, 1% wrong", .42, .01, .0008), ("by meaning, checked by a small model", .38, .004, .0088)): a = month(n, h, w, l); print(f"{m:41} | {a[0]:6,.0f} | {a[1]:10,.0f} | {a[2]:13,.0f} | {a[3]:,.0f}")
    print(f"\nfrom which share of wrong hits on does the cache cost more than it saves? {(.141 - .0008 / .42) / (.3 * 25):.1%} of the hits, however many there are"); print("and if each answer costs ₹3 (an agent with many steps)?", f"{(3 - .0008 / .42) / (.3 * 25):.0%}")
