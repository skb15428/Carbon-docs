# Purpose: the card's full: put what isn't needed right now into ordinary memory or on the disk (offloading). A calculation of what fits then, and what the slow road costs per step.
LINE = {"card to card (NVLink 5)": 900e9, "ordinary memory (PCIe 5)": 55e9, "disk (4 NVMe)": 24e9}
def step(n, card_gb, tok=6e3 * 8e9, tokens=8192, adam="card", weights="card"):          # seconds per step, GB on the card
    calc = tokens / (tok / n); road = {"card": 0, "memory": 55e9, "disk": 24e9}; move = (2 * n * 2 / road[adam] if adam != "card" else 0) * (1 if adam == "memory" else 4) + (2 * n * 2 / road[weights] if weights != "card" else 0); host = n * 10 / 60e9 * .6 if adam != "card" else 0
    on = (n * 2 if weights == "card" else n * 2 / 40) + (n * 10 if adam == "card" else 0) + 6e9; return calc, max(calc, calc + move * .6 + host), on / 1e9
if __name__ == "__main__":
    print("one card with 80 GB, everything is trained     | on the card | seconds per step | of which calculating")
    for n, name in ((8e9, "8B"), (32e9, "32B")):
        for t, kw in (("everything on the card", {}), ("Adam in ordinary memory", dict(adam="memory")), ("Adam and weights in ordinary memory", dict(adam="memory", weights="memory")), ("Adam on the disk", dict(adam="disk", weights="memory"))): c, s, g = step(n, 80, **kw); print(f"{name:4} {t:41} | {g:8.0f} GB | " + (f"{s:16.1f} | {c / s:.0%}" if g < 78 else "doesn't fit"))
    print("\nhow long 16 GB (8B with 16 bits) are on the road:"); [print(f"   {k:26} {16e9 / v:5.2f} s") for k, v in LINE.items()]
