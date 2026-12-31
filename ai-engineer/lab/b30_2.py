# Purpose: testing code that calls a model: triage() takes the model client as an argument, so tests pass in a fake that returns scripted replies. Eight pytest tests cover parsing, one repair retry, the fallback, timeouts and routing in a fraction of a second; the real model, asked the same thing five times, shows why exact-text tests on it would be flaky.
import os, subprocess, sys, tempfile, textwrap, time
from typing import Protocol
from pydantic import ValidationError
from b30_1 import PROMPT, Ticket, parse
class ModelClient(Protocol):
    def complete(self, system: str, user: str) -> str: ...
FALLBACK = Ticket(intent="other", urgency=3, summary="Could not read the message automatically; needs a person.")
def triage(message: str, client: ModelClient) -> tuple[Ticket, bool]:
    """Returns (ticket, needs_review). One repair attempt with the error shown to the model; then a safe fallback."""
    user = message
    for attempt in range(2):
        try: reply = client.complete(PROMPT, user)
        except TimeoutError: return FALLBACK, True
        try: return parse(reply), False
        except (ValueError, ValidationError) as e: user = f"{message}\n\nYour last reply was not valid: {str(e)[:200]}. Reply with the JSON only."
    return FALLBACK, True
def route(t: Ticket) -> str:                                                  # plain business rules: no model involved
    if t.intent == "complaint" and t.urgency >= 4: return "senior agent, within 1 hour"
    if t.intent == "where_is_order" and t.order_id: return "tracking bot"
    if t.intent == "return": return "returns desk"
    return "general queue"
class FakeClient:
    def __init__(self, *replies): self.replies, self.calls = list(replies), []
    def complete(self, system: str, user: str) -> str:
        self.calls.append(user); r = self.replies.pop(0)
        if isinstance(r, Exception): raise r
        return r

TESTS = '''
from b30_2 import FakeClient, triage, route, FALLBACK
from b30_1 import Ticket
OK = '{"intent": "complaint", "order_id": "KH-2026-15151", "urgency": 4, "summary": "Torn cushion."}'
def test_parses_a_good_reply():
    t, review = triage("The sofa arrived torn", FakeClient(OK)); assert t.intent == "complaint" and t.order_id == "KH-2026-15151" and not review
def test_text_around_json_is_fine():
    t, _ = triage("m", FakeClient("Sure: " + OK + " thanks")); assert t.urgency == 4
def test_repairs_once_and_shows_the_error():
    c = FakeClient('{"intent": "refund"}', OK); t, review = triage("m", c)
    assert t.intent == "complaint" and not review and len(c.calls) == 2 and "not valid" in c.calls[1]
def test_falls_back_after_two_bad_replies():
    t, review = triage("m", FakeClient("no idea", "still no")); assert t == FALLBACK and review
def test_timeout_falls_back():
    t, review = triage("m", FakeClient(TimeoutError())); assert t == FALLBACK and review
def test_message_reaches_the_model():
    c = FakeClient(OK); triage("Where is KH-2026-88892?", c); assert "KH-2026-88892" in c.calls[0]
def test_urgent_complaint_goes_to_a_senior():
    assert route(Ticket(intent="complaint", urgency=5, summary="x")) == "senior agent, within 1 hour"
def test_tracking_needs_an_order_number():
    assert route(Ticket(intent="where_is_order", urgency=2, summary="x")) == "general queue"
    assert route(Ticket(intent="where_is_order", order_id="KH-2026-10417", urgency=2, summary="x")) == "tracking bot"
'''
if __name__ == "__main__":
    d = tempfile.mkdtemp(); open(f"{d}/test_triage.py", "w").write(textwrap.dedent(TESTS))
    t0 = time.perf_counter()
    out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", d], capture_output=True, text=True, env={**os.environ, "PYTHONPATH": os.path.dirname(os.path.abspath(__file__))})
    print(f"pytest with a fake client: {out.stdout.strip().splitlines()[-1]}  (whole run {time.perf_counter() - t0:.1f} s, Python start-up included)")

    from lab import llm
    class Local:
        def __init__(self, temperature): self.t = temperature
        def complete(self, system, user):
            r = llm().create_chat_completion([{"role": "system", "content": system}, {"role": "user", "content": user + " /no_think"}], max_tokens=120, temperature=self.t, seed=None if self.t else 0)
            return r["choices"][0]["message"]["content"].split("</think>")[-1]
    msg = "The sofa arrived with a torn cushion. Very disappointed. KH-2026-15151"
    for temp in (0.7, 0.0):
        t0 = time.perf_counter(); got = [triage(msg, Local(temp))[0] for _ in range(5)]
        print(f"\nthe real model, same message 5 times at temperature {temp}: {(time.perf_counter() - t0) / 5:.1f} s each")
        print(f"  intents {sorted({g.intent for g in got})}, urgencies {sorted({g.urgency for g in got})}, {len({g.summary for g in got})} different summar{'y' if len({g.summary for g in got}) == 1 else 'ies'}")
        print(f"  e.g. “{got[0].summary}”")
