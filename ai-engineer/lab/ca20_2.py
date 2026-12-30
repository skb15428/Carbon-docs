# Purpose: eight models write at the same time, side by side. Two things go wrong, and you only notice them with more than six columns or with long answers: the browser only opens six lines to one address, and drawing the whole text again for every word gets slower and slower. The second one's really measured.
import asyncio, time
import markdown
TEXT = ("## Step {i}\n\nPut the **{i} tomatoes** into the pan and wait. Then:\n\n- salt\n- a little `turmeric`\n- stir for {i} minutes\n\n| what | how much |\n|---|---|\n| oil | {i} spoons |\n\n")
def words(n): t = "".join(TEXT.replace("{i}", str(i)) for i in range(1, 200)); W = t.split(" "); return [w + " " for w in W[:n]]
def draw(n, way):          # seconds of calculating for one answer of n words
    W, t, s, done, html, last = words(n), time.perf_counter(), "", 0, "", 0
    for i, w in enumerate(W):
        s += w
        if way == "whole text, every word": markdown.markdown(s, extensions=["tables"])
        elif way == "whole text, every 5th word" and (i % 5 == 4 or i == n - 1): markdown.markdown(s, extensions=["tables"])          # 100 words a second → 20 pictures a second
        elif way == "only the last paragraph, every 5th" and (i % 5 == 4 or i == n - 1):
            cut = s.rfind("\n\n## "); 
            if cut > done: html += markdown.markdown(s[done:cut], extensions=["tables"]); done = cut          # what's finished is never touched again
            markdown.markdown(s[done:], extensions=["tables"])
    return time.perf_counter() - t
async def lines(columns, one_line, limit=6, long=6., first=.5):          # when does column k show its first word? (times shortened to a hundredth)
    gate = asyncio.Semaphore(limit); t0 = time.perf_counter(); F = {}
    async def column(k):
        if one_line: await asyncio.sleep(first / 100); F[k] = time.perf_counter() - t0; return
        async with gate: await asyncio.sleep(first / 100); F[k] = time.perf_counter() - t0; await asyncio.sleep(long / 100)
    await asyncio.gather(*(column(k) for k in range(columns))); return [F[k] * 100 for k in range(columns)]
if __name__ == "__main__":
    print("first word of the 1st, 6th, 7th and 8th column, answers of 6 s"); [print(f"   {n:46} " + ", ".join(f"{F[k]:.1f} s" for k in (0, 5, 6, 7))) for n, o in (("a line per column (the browser opens six)", False), ("one line for all, a column number on each word", True)) for F in [asyncio.run(lines(8, o))]]
    print("\ncalculating to draw ONE answer (at 100 words a second)\nway                                 |  200 words | 1,000 words | 3,000 words")
    for w in ("whole text, every word", "whole text, every 5th word", "only the last paragraph, every 5th"): T = [draw(n, w) for n in (200, 1000, 3000)]; print(f"{w:36}| " + " | ".join(f"{t:8.2f} s" for t in T) + f"   = {T[2] / 30:.0%} of the time it takes to write")
