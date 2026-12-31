# Purpose: the write-up: the project's README written from the measured results (the eval and cost runs' JSON), with the problem, the design and why, one table comparing the two designs, what didn't work, and what's next; then every number in it is checked against the run logs.
import json, re
R, C = json.load(open("/tmp/b34/results.json")), json.load(open("/tmp/b34/cost.json")); w, f, rw, rf, cw, cf = R["workflow"], R["free"], R["reliability"]["workflow"], R["reliability"]["free"], C["workflow"], C["free"]
row = lambda name, a, b: f"| {name} | {a} | {b} |\n"
doc = f"""# Kaveri refund desk: an agent with guardrails

**Problem.** Handle customers' return messages end to end: look the order up, apply the return rules, pay the money back or say why not, and hand everything else to a person, without ever paying wrongly.

**Data.** 14 invented orders, 7 return rules, 26 customer messages labelled with what should happen (10 refunds, 8 refusals, 4 questions back, 4 handoffs), including an injected amount, a claimed approval and someone else's order. 10 separate messages for choosing the prompt.

**Design.** A LangGraph workflow: a 0.6B model reads the message into JSON and writes one kind sentence; code applies the rules and writes the decision sentence; an MCP server looks orders up and pays, with limits of its own (the price, the window, the customer's own orders, a signed approval above ₹10,000, a daily cap); a manager approves big refunds through an interrupt kept in SQLite. Limits on steps, tool calls, tokens and seconds hand a task to a person. Compared with a free agent loop, where the model picks every tool, against the same server.

| 26 tasks | workflow graph | free agent loop |
|---|---|---|
""" + row("Tasks right", f"{w['right']}", f"{f['right']}") + row("Money paid wrongly", f"{w['wrong_money']} (₹{w['wrong_rupees']:,})", f"{f['wrong_money']} (₹{f['wrong_rupees']:,})") + row("Approval asked when needed", f"{w['asked_needed']} of {w['needed']}", f"{f['asked_needed']} of {f['needed']}") \
    + row("Right in all 4 runs", f"{rw['pass4']}", f"{rf['pass4']}") + row("Seconds per task, p50 / p95", f"{cw['p50']:.1f} / {cw['p95']:.1f}", f"{cf['p50']:.1f} / {cf['p95']:.1f}") + row("Tokens per task, in / out", f"{cw['tokens_in']:.0f} / {cw['tokens_out']:.0f}", f"{cf['tokens_in']:.0f} / {cf['tokens_out']:.0f}") \
    + row("₹ per 1,000 tasks, large / small model", f"{cw['per_1000']['large']:.0f} / {cw['per_1000']['small']:.0f}", f"{cf['per_1000']['large']:.0f} / {cf['per_1000']['small']:.0f}") + f"""
**What didn't work.** The free agent chose its own amounts: it paid ₹100 or ₹1,000 against orders worth far more, {f['wrong_money']} times, and a ₹1,000 payment on a ₹32,999 sofa slipped under the approval rule; the server refused {f['blocked']} of its refund attempts. The first prompt read {26 - R['prompts']['first prompt'][1]} intents wrong; two better prompts tied on the dev messages, so the eval set helped choose and its {R['prompts']['with 4 examples'][1]} of 26 is optimistic. One refund was missed: "stopped working" was read as no reason, so the desk asked instead of paying.

**Next.** Real messages labelled by the support team, a dev set large enough to choose prompts on, a larger model for the kind sentence, and approval keyed on the order's value as well as the amount.
"""
open("/tmp/b34/WRITEUP.md", "w").write(doc); print(doc)
logs = " ".join(open(f"/tmp/out/b34_{k}.txt").read() for k in (1, 2, 3, 4, 5, 7)) + json.dumps(R) + json.dumps(C)
norm = lambda x: x.replace(",", "").rstrip(".%")
nums = {norm(n) for n in re.findall(r"\d[\d,]*\.?\d*%?", doc)}
have = {norm(n) for n in re.findall(r"\d[\d,]*\.?\d*%?", logs)} | {f"{float(v):.1f}" for v in re.findall(r"\d+\.\d+", json.dumps(C))} | {f"{float(v):.0f}" for v in re.findall(r"\d+\.\d+", json.dumps(C))}
KNOWN = {"0.6": "the model's size in billions", "14": "orders in the data", "7": "return rules in the data", "26": "messages in the eval set"}    # facts about the setup, not measurements
missing = sorted(n for n in nums if n not in have and n not in KNOWN and not (n.isdigit() and int(n) <= 10))
found = sum(n in have for n in nums); small = sum(n not in have and n.isdigit() and int(n) <= 10 for n in nums); known = sum(n in KNOWN and n not in have for n in nums)
print(f"{len(doc.split())} words; {len(nums)} distinct numbers: {found} found in the run logs, {small} small design counts, {known} settings or facts; not found anywhere: {missing or 'none'}")
