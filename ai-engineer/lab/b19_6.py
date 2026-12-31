# Purpose: exercise solution: predict how many users a second 4 seats can take from one quiet measurement, then check the prediction with a real load test.
import asyncio, random, time, httpx
from minivllm import Engine, prompt
from llmserve import start_mini, stop, astream
import shop
QS = [q for q, *_ in shop.Q]

# 1) one quiet measurement: 4 users together, how long until all four answers are done?
e = Engine(seats=4, ctx_per_seat=512); done = []
t = time.time()
for k in range(4): e.submit(prompt(QS[k]), 32, lambda p: done.append(time.time()) if p is None else None)
while e.step(): pass
answer_s = time.time() - t; e.close()
capacity = 4 / answer_s                         # 4 seats, each frees up every answer_s seconds
safe = 0.6 * capacity                           # leave room: random arrivals bunch up
print(f"4 answers together took {answer_s:.1f} s -> at most {capacity:.2f} users/s; plan for {safe:.2f}")

# 2) check it: random arrivals for 40 s at the planned load, and at 1.5 x the most
async def load(url, rate, secs=40, seed=1):
    rnd = random.Random(seed); tasks = []
    async with httpx.AsyncClient(timeout=None) as c:
        t0 = time.time(); t = 0
        while (t := t + rnd.expovariate(rate)) < secs:
            await asyncio.sleep(max(0, t0 + t - time.time()))
            tasks.append(asyncio.create_task(astream(url, rnd.choice(QS), 32, c)))
        res = await asyncio.gather(*tasks)
    return sorted(r["ttft"] for r in res)[int(0.95 * len(res))]
p, url, _ = start_mini(seats=4, port=8033)
try:
    at_plan, over = asyncio.run(load(url, safe)), asyncio.run(load(url, 1.5 * capacity))
finally:
    stop(p)
print(f"slowest 5% wait for the first piece: {at_plan:.1f} s at the planned load, {over:.1f} s at 1.5 x the most")
assert at_plan <= 2, "the plan was too optimistic"
assert over > 2, "it should break above its capacity"
print("everything right")
