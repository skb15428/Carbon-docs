# Purpose: the words go out one by one, to a hundred people at the same time. Five of them sit on a train with a bad connection, ten close the page. Really run with asyncio: what happens to the others if the server waits for each one until he's got his word?
import asyncio, random, time
async def serve(way, people=100, words=60, step=.004, slow=5, leave=10, full=16):
    r = random.Random(0); S = set(r.sample(range(people), slow)); L = set(r.sample([i for i in range(people) if i not in S], leave)); got, gone, work, dropped = {i: [] for i in range(people)}, set(), [0, 0], 0
    async def phone(i):          # how long the line takes for one word
        await asyncio.sleep(.03 if i in S else 0); got[i].append(time.perf_counter())
        if i in L and len(got[i]) == 10: gone.add(i)          # closes the page after ten words
    t0 = time.perf_counter(); boxes = {i: asyncio.Queue(full) for i in range(people)}; on = set(range(people))
    async def postman(i):          # one per person: takes the words out of the box and sends them, all that are there in one go
        while True:
            n = await boxes[i].get(); m = 1
            while not boxes[i].empty(): boxes[i].get_nowait(); m += 1
            await asyncio.sleep(.03 if i in S else 0); now = time.perf_counter(); got[i] += [now] * m
            if i in L and len(got[i]) >= 10: gone.add(i)
    P = [asyncio.create_task(postman(i)) for i in range(people)] if way == "boxes" else []
    for w in range(words):
        await asyncio.sleep(step)          # the card calculates a word for everybody
        if way == "boxes": on -= gone          # whoever has gone gives up his place at once
        for i in list(on):
            work[0] += 1; work[1] += i in gone
            if way == "wait": await phone(i)
            elif boxes[i].full(): on.discard(i); dropped += 1          # box full: he's put aside for the moment, the others go on
            else: boxes[i].put_nowait(w)
    end = time.perf_counter() - t0; await asyncio.sleep(.05); [p.cancel() for p in P]; fast = [v for i, v in got.items() if i not in S | L]; gaps = [b - a for v in fast for a, b in zip(v, v[1:]) if b > a]; return end, 1000 * sum(gaps) / max(1, len(gaps)), work[1] / work[0], dropped
SPLIT = "नमस्ते 🙏"
def pieces(text, n=4): b = text.encode(); return [b[i:i + n] for i in range(0, len(b), n)]
def careful(P):          # keep back what isn't a complete sign yet
    import codecs; d = codecs.getincrementaldecoder("utf-8")(); return [d.decode(p) for p in P]
if __name__ == "__main__":
    print("100 people, 60 words each, 4 ms per word; 5 with a slow line (30 ms a word), 10 leave after 10 words\n\nway                                     | all words out after | pause between two words for the others | calculated for people who've gone")
    for n, w in (("wait until each has got his word", "wait"), ("a box for each, a postman empties it", "boxes")): e, g, v, d = asyncio.run(serve(w)); print(f"{n:40}| {e:17.2f} s | {g:35.1f} ms | {v:6.0%}" + (f"   (put aside: {d})" if d else ""))
    P = pieces(SPLIT); print(f"\n“{SPLIT}” in pieces of 4 bytes, sent as they come: {''.join(p.decode('utf-8', 'replace') for p in P)}\nkept back until the sign's complete:              {''.join(careful(P))}")
