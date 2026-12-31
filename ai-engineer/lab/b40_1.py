# Purpose: step 1: scoping a four-hour take-home. Looks at the data first (the first 20 minutes), then fits the prompt's requirements into 240 minutes with a 30-minute buffer: must-haves first, then should-haves, and writes down what is cut.
import os, sys, statistics
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "takehome"))
from triage import load
PROMPT = ("Kaveri Bank's support team gets about 10,000 messages a day. Build a service that routes each message to one of the 77 intents, "
          "sends the ones it is unsure about to a person, and show us how well it works. Spend no more than four hours. Any tools are fine, including LLMs.")
tr, te = load("train"), load("test"); a, b = Counter(l for _, l in tr), Counter(l for _, l in te)
seen = {t.lower().strip() for t, _ in tr}; both = [t for t, _ in te if t.lower().strip() in seen]
labels = {}
for t, l in tr: labels.setdefault(t.lower().strip(), set()).add(l)
w = [len(t.split()) for t, _ in tr + te]
print(f"the data: {len(tr):,} training and {len(te):,} test messages, {len(a)} intents")
print(f"  training messages per intent: {min(a.values())} to {max(a.values())}; test: {min(b.values())} to {max(b.values())} (balanced, unlike real traffic)")
print(f"  words per message: median {statistics.median(w):.0f}, longest {max(w)}")
print(f"  test messages that also appear in training: {len(both)} ({len(both) / len(te):.1%}); texts with two different labels: {sum(len(v) > 1 for v in labels.values())}")
PLAN = [("must", "read the prompt, write down questions", 5), ("must", "look at the data", 20), ("must", "baseline and a one-command eval", 35), ("must", "a better model", 35),
        ("must", "unsure messages to a person", 20), ("must", "README", 30), ("should", "tests", 20), ("should", "try an LLM, time-boxed", 20),
        ("should", "a second embedding model", 10), ("should", "HTTP endpoint", 15), ("could", "Docker image", 20), ("could", "web demo page", 40), ("could", "fine-tune the encoder", 60)]
BUDGET, BUFFER = 240, 30; used = 0; cut = []
print(f"\nplanned minutes (estimates), budget {BUDGET} with a {BUFFER}-minute buffer:")
for kind, task, m in PLAN:
    if used + m <= BUDGET - BUFFER: used += m; print(f"  {kind:7}{task:40}{m:4}  total {used}")
    else: cut.append(f"{task} ({m})")
print(f"  buffer {BUFFER}: total {used + BUFFER} of {BUDGET}")
print("cut, and said so in the README:", "; ".join(cut))
print(f"must-haves: {sum(m for k, _, m in PLAN if k == 'must')} minutes; should-haves: {sum(m for k, _, m in PLAN if k == 'should')}; could-haves: {sum(m for k, _, m in PLAN if k == 'could')}")
LIVE = [("questions", 5), ("look at the data", 5), ("baseline, scored", 15), ("one improvement, scored", 15), ("unsure to a person", 10), ("what next, out loud", 5)]
print("a 60-minute live build, the same order with less in each:", ", ".join(f"{t} {m}" for t, m in LIVE), f"= {sum(m for _, m in LIVE)} minutes, 5 spare")
