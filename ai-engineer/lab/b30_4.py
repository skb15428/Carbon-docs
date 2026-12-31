# Purpose: what to unit test and what to eval: the same triage() measured on 48 labelled messages. Model behaviour is a rate with a range (an eval, with a threshold); a single-example “unit test” of the model passes or fails by luck; and the order number, which code can read with a pattern, shouldn’t be the model’s job at all.
import math, re, time
from collections import Counter
from b30_2 import triage
from tickets import MESSAGES
from lab import llm
class Local:
    def __init__(self, temperature=0.): self.t = temperature
    def complete(self, system, user):
        r = llm().create_chat_completion([{"role": "system", "content": system}, {"role": "user", "content": user + " /no_think"}], max_tokens=120, temperature=self.t, seed=None if self.t else 0)
        return r["choices"][0]["message"]["content"].split("</think>")[-1]
def wilson(k, n, z=1.96):
    p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return c - h, c + h
t0 = time.perf_counter(); got = [(triage(m, Local())[0], intent, oid) for m, intent, oid in MESSAGES]
k = sum(t.intent == intent for t, intent, _ in got); lo, hi = wilson(k, len(got))
print(f"eval, 48 labelled messages ({(time.perf_counter() - t0) / 48:.1f} s each): intent right {k}/48 = {k / 48:.0%}, 95% range {lo:.0%}–{hi:.0%}")
conf = Counter((intent, t.intent) for t, intent, _ in got if t.intent != intent)
print("  most common mistakes: " + ", ".join(f"{a} → {b} ×{n}" for (a, b), n in conf.most_common(3)))
oid_model = sum(t.order_id == oid for t, _, oid in got)
PAT = re.compile(r"KH-\d{4}-\d{5}"); oid_code = sum(((m := PAT.search(msg)) and m.group()) == oid for msg, _, oid in MESSAGES)
print(f"order numbers: the model got {oid_model}/48 right, a regular expression {oid_code}/48: that part is code’s job, and a unit test’s")
THRESHOLD = .70
print(f"as a test, “intent accuracy ≥ {THRESHOLD:.0%}”: {'pass' if k / 48 >= THRESHOLD else 'FAIL'} at {k / 48:.0%}; with a range of {lo:.0%}–{hi:.0%}, 48 examples can’t settle {k / 48:.0%} against {THRESHOLD:.0%} for sure")

msg = "Do you have this sofa in green?"
runs = [triage(msg, Local(0.7))[0].intent == "other" for _ in range(10)]
print(f"\na single-example “unit test” of the model (“{msg}” → other) at temperature 0.7: passed {sum(runs)} of 10 runs")
print("at temperature 0 it passes or fails the same way every time, until the model or the prompt changes")
