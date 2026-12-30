# Purpose: what does a minute cost? Three parts of your own, one model that hears and speaks by itself, and a ready-made service. The catch with the one that hears and speaks: every turn it listens to the whole call again. Prices December 2026, $1 = ₹90.
def parts(minutes=4, turns=5): stt = .0043 * 90; tts = .45 * 900 * 15e-6 * 90; llm = turns * (2600 * 80e-6 * .35 + 45 * 400e-6); return stt + tts + llm          # ₹ a minute: listening by the minute, speaking by the letter (agent speaks 45% of the time), thinking by the token
def realtime(minutes=4, turns=5, cache=True, IN=32, CACHED=.40, OUT=64):          # 10 tokens a second heard, 20 spoken
    cost = past = 0
    for i in range(int(minutes * turns)): heard, said = 60 / turns * .55 * 10, 60 / turns * .45 * 20; cost += past * (CACHED if cache else IN) + heard * IN + said * OUT; past += heard + said
    return cost / 1e6 * 90 / minutes
if __name__ == "__main__":
    print("way                                          | ₹ a minute, call of 4 min | of 15 min")
    for n, f in {"three parts (listen, think, speak)": parts, "one speech model, earlier part from the cache": realtime, "one speech model, no cache": lambda minutes: realtime(minutes, cache=False), "speech model by the minute + own thinking": lambda minutes: .05 * 90 + 5 * 45 * 400e-6 + 1.2, "ready-made Indian service, all included": lambda minutes: 3.5}.items(): print(f"{n:44} | {f(minutes=4):25.2f} | {f(minutes=15):.2f}")
    person = 300 / 60 / .75; print(f"\na person: ₹{person:.1f} a minute (₹300 an hour, talks 75% of the time). 40,000 calls of 4 minutes a day: ready-made ₹{40_000 * 4 * 3.9 / 1e5:.1f} lakh with telephone, people ₹{40_000 * 4 * person / 1e5:.1f} lakh")
