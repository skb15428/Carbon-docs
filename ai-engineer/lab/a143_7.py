# Purpose: from an annoyed customer to a test that stays for ever. A trace with a thumb pointing down becomes an eval case: question, frozen sources, versions, what would've been right. Then we play it to the old prompt and to two repairs, and see which one's any good.
import json
from rag import P, answer, search
from lab import ask
from rag import SYSTEM, sources
TRACE = dict(id="t-4711", question="How long do I have to send back a mixer?", prompt="chat-v8", model="large-1-2026-10-02", found=["returns-2025#Return window", "returns-2026#Return window"], answer="You have 30 days.", thumb="down", comment="It says 45 days on the web page!")
def to_case(t, want, reason): return dict(id=f"from-{t['id']}", question=t["question"], sources=t["found"], want=want, reason=reason, was=t["answer"], versions=dict(prompt=t["prompt"], model=t["model"]))
def run(case, system, keep=lambda s: True): H = [next(p for p in P if p[0] == s) for s in case["sources"] if keep(s)]; return ask(f"Question: {case['question']}\n\nSources:\n{sources(H)}\n\nAnswer in one short sentence with the exact numbers.", system, max_tokens=40)
OLD, NEW = "You are the assistant of the shop Kaveri Home. Answer from the first source.", SYSTEM + " If one source is marked as an old version, use only the newer one."
if __name__ == "__main__":
    c = to_case(TRACE, "45", "old version of the returns policy stood first"); print(json.dumps(c, ensure_ascii=False, indent=1)); print()
    for n, s, k in (("old prompt", OLD, lambda s: True), ("repair 1, a sentence in the prompt", NEW, lambda s: True), ("repair 2, old versions are thrown out before the prompt", SYSTEM, lambda s: "2025" not in s)): a = run(c, s, k); print(f"{n}: {a!r} → {'✓' if c['want'] in a else '✗'}")
    print("\nthe sources are frozen in the case: otherwise tomorrow's index decides whether the test passes")
