# Purpose: what does a report cost? Three sizes, and where the money goes: planning, reading, checking, writing. And what does it bring to let a small model read? Prices December 2026: large model ₹80/₹400 per million, from the cache 8, small one ₹9/₹45, a search ₹0.45.
LARGE, SMALL = (80e-6, 8e-6, 400e-6), (9e-6, .9e-6, 45e-6)
def cost(m, new, cached, out): return new * m[0] + cached * m[1] + out * m[2]
def report(pages, helpers, words, reader=LARGE, rounds=3):
    r = pages // helpers; note = 80; D = {"plan, steer": cost(LARGE, 6_000 + rounds * 4_000, rounds * 8_000, 2_500 * rounds), "search": pages / 5 * .45, "read the pages": helpers * sum(cost(reader, 1_800, 3_000 + min(i, 25) * note, note + 60) for i in range(r)), "check the statements": cost(LARGE, words / 14 * 500, words / 14 * 300, words / 14 * 40), "write": cost(LARGE, pages * note, 4_000, words * 1.5)}; return D
if __name__ == "__main__":
    print("size                               | ₹ together | " + " | ".join(report(10, 1, 100)))
    for n, a in {"quick: 12 pages, 400 words": (12, 1, 400), "normal: 80 pages, 1,500 words": (80, 5, 1500), "large: 400 pages, 5,000 words": (400, 12, 5000), "large, a small model reads": (400, 12, 5000, SMALL)}.items(): D = report(*a); print(f"{n:34} | {sum(D.values()):10.1f} | " + " | ".join(f"{v:{len(k)}.1f}" for k, v in D.items()))
    print(f"\nby hand: a day = ₹12,000. And if all 400 pages lay in one conversation: ₹{sum(cost(LARGE, 1_800, 3_000 + i * 1_800, 140) for i in range(400)):,.0f}, even with a cache")
