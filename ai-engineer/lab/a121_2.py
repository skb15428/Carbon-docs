# Purpose: how long does it feel? The same answer (250 tokens at 67 per second) shown in five ways: when is there something to read, and how long does the person wait altogether, if they read 6 tokens a second?
def wait(first, rate, n, read=6., chunk=1, hold=0., filler=0):          # first: seconds until the first token; chunk: shown in pieces of so many tokens; hold: checking per piece; filler: empty words at the beginning
    t, idle, begin = 0., 0., None
    for i in range(0, n, chunk):
        there = first + (min(i + chunk, n)) / rate + hold; begin = there if begin is None else begin; idle += max(0., there - t); t = max(t, there) + chunk / read
    return first + (filler + chunk) / rate + hold, idle, t
if __name__ == "__main__":
    F = 1.58          # check, rewrite, search, first token
    print("way                                          | first useful word | waits altogether | has read everything after")
    for n, a in (("everything at once, at the end", dict(chunk=250)), ("token by token", {}), ("sentence by sentence, each one checked", dict(chunk=20, hold=.3)), ("token by token, but first 25 empty words", dict(filler=25)), ("half as long an answer, token by token", dict(n=125))): n_ = a.pop("n", 250); b, w, e = wait(F, 67, n_ + a.get("filler", 0), **a); print(f"{n:44} | {b:15.1f} s | {w:14.1f} s | {e:.0f} s")
    print("\nreading: about 6 tokens a second. From 10 tokens a second on nobody waits for the writing any more; quicker only helps programs")
