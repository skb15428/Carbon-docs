# Purpose: solution to the exercise: the last stage. From 300 judged films make a page of ten: nothing seen already, at most two of a maker, not three of the same subject in a row, one place for something new, and a rule book that always wins.
def page(films, seen=(), blocked=(), child=False, k=10, per_maker=2, row=2, new_at=4):
    F = sorted((f for f in films if f["id"] not in seen and f["maker"] not in blocked and not (child and f["adult"])), key=lambda f: -f["score"]); out, makers = [], {}
    ok = lambda f, strict: makers.get(f["maker"], 0) < per_maker and not (strict and len(out) >= row and all(g["subject"] == f["subject"] for g in out[-row:]))
    while len(out) < k and F:
        want_new = len(out) == new_at - 1 and not any(f["views"] < 100 for f in out); pool = [f for f in F if f["views"] < 100] if want_new else F
        f = next((f for f in pool if ok(f, True)), None) or next((f for f in F if ok(f, True)), None) or next((f for f in F if ok(f, False)), None)          # rather a third of the same subject than an empty place
        if not f: break
        F.remove(f); out.append(f); makers[f["maker"]] = makers.get(f["maker"], 0) + 1
    return out
if __name__ == "__main__":
    import random
    r = random.Random(0); L = [dict(id=i, maker=r.randrange(40) if i > 12 else 1, subject=r.choice(["cooking"] * 5 + ["trains", "chess"]), score=r.random() + (1 if i <= 12 else 0), views=r.choice([5, 5000, 90_000]) if i > 12 else 90_000, adult=i % 7 == 0) for i in range(300)]; P = page(L, seen={1, 2}, blocked={7})
    for n, f in enumerate(P, 1): print(f"{n:2} {f['subject']:8} maker {f['maker']:2} {f['score']:.2f} {'← new' if f['views'] < 100 else ''}")
    assert len(P) == 10 and len({f["id"] for f in P}) == 10 and not {1, 2} & {f["id"] for f in P}; assert max(sum(f["maker"] == m for f in P) for m in {f["maker"] for f in P}) <= 2 and all(f["maker"] != 7 for f in P)
    assert P[3]["views"] < 100 and not any(P[i]["subject"] == P[i + 1]["subject"] == P[i + 2]["subject"] for i in range(8)); assert not any(f["adult"] for f in page(L, child=True)); T = [dict(id=i, maker=i, subject="chess", score=i, views=9999, adult=False) for i in range(5)]; assert [f["id"] for f in page(T)] == [4, 3, 2, 1, 0]; assert page([]) == []; print("everything right")
