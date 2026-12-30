# Purpose: is it still working, or is it stuck? “I'm alive” every ten seconds says nothing: a loop's alive too. Four watchmen on 3,000 tasks: some are slow but fine, some hang, some go round in circles, and two agents throw the same thing back and forth.
import hashlib, random
def task(r):          # what comes in: a list of (time, sign of life, state of the work); really finished after …
    k = r.choices(["fine", "slow", "hangs", "circle", "ping-pong"], [.78, .14, .03, .03, .02])[0]; T, t, step = [], 0., 0; need = {"fine": 12, "slow": 45}.get(k, 10 ** 9); cut = r.randrange(2, 9)
    while t < 1800 and step < need:
        t += r.uniform(5, 15); step += 1
        if k == "hangs" and step > cut: break
        state = f"s{step}" if k in ("fine", "slow") or step <= cut else f"c{step % 3}" if k == "circle" else f"draft {step % 2}"          # a circle: always the same three states again
        T.append((t, state))
    return k, T, t if k in ("fine", "slow") else None
def watch(kind, T, end):          # → when does it ring? (None: never)
    seen, last = {}, 0.
    if kind == "over 3 minutes": return 180. if (end or 1e9) > 180 else None
    for t, s in T + ([(1e9, None)] if end is None and len(T) < 100 else []):
        if t - last > 45: return last + 45          # no sign of life for 45 s
        last = t
        if kind != "sign of life":
            seen[s] = seen.get(s, 0) + 1
            if seen[s] >= 3: return t          # the same state for the third time: no progress
    return None
if __name__ == "__main__":
    r = random.Random(0); L = [task(r) for _ in range(3000)]; bad = [x for x in L if x[2] is None]; good = [x for x in L if x[2]]; print(f"3,000 tasks: {len(good)} fine or only slow, {len(bad)} really stuck\n\nwatchman                          | stuck ones found | noticed after | good ones stopped by mistake")
    for n in ("over 3 minutes", "sign of life", "sign of life + same state 3 times"): W = [watch(n, T, e) for _, T, e in bad]; F = [watch(n, T, e) for _, T, e in good]; hit = [w for w in W if w is not None and w < 1800]; print(f"{n:34}| {len(hit) / len(bad):16.0%} | {sorted(hit)[len(hit) // 2]:10.0f} s | {sum(f is not None for f in F) / len(F):.1%}")
    kinds = {k: sum(watch('sign of life', T, None) is not None for a, T, e in bad if a == k) for k in ("hangs", "circle", "ping-pong")}; print(f"\nthe pure sign of life finds: {kinds}")
    print("\nand then? 1,000 stuck ones, tried again\nhow                               | saved | attempts"); p = random.Random(1)
    for n, base, more in (("the same thing once more, 3 times", .22, .0), ("fresh start, without the old notes", .45, .0), ("fresh start, then another way", .45, .25)):
        ok = tries = 0
        for _ in range(1000):
            same = p.random()          # how nasty is this case? the same attempt fails in the same way
            for k in range(3):
                tries += 1
                if same < base + more * k + (.04 * k if more == 0 else 0): ok += 1; break
        print(f"{n:34}| {ok / 1000:5.0%} | {tries / 1000:.1f}")
