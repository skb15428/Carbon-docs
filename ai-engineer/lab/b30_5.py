# Purpose: a clean project layout for the triage service, written out and checked the way CI would: src/ package with the model client kept at the edge, the prompt as a file, unit tests with a fake, evals marked separately and replayed from a cassette; then ruff, mypy --strict, the fast tests, one recording run against the real model and the replayed eval.
import os, shutil, subprocess, sys, textwrap, time
from tickets import MESSAGES
ROOT = "/tmp/kaveri-support"; shutil.rmtree(ROOT, ignore_errors=True)
FILES = {
"pyproject.toml": '''
[project]
name = "kaveri-support"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["pydantic>=2"]
[tool.pytest.ini_options]
markers = ["eval: measures the model on labelled examples (slow; replayed from a cassette)"]
addopts = "-q -p no:cacheprovider"
pythonpath = ["src", "tests"]
[tool.mypy]
strict = true
[tool.ruff]
line-length = 120
[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
''',
"src/kaveri_support/__init__.py": "",
"src/kaveri_support/prompts/triage.txt": "Read the customer message and reply with JSON only, with these fields: intent (one of where_is_order, return, complaint, other), urgency (1 to 5), summary (one short sentence).\n",
"src/kaveri_support/models.py": '''
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Intent = Literal["where_is_order", "return", "complaint", "other"]


class Ticket(BaseModel):
    model_config = ConfigDict(extra="forbid")
    intent: Intent
    order_id: str | None = Field(default=None, pattern=r"^KH-[0-9]{4}-[0-9]{5}$")
    urgency: int = Field(ge=1, le=5)
    summary: str = Field(max_length=120)
''',
"src/kaveri_support/triage.py": '''
"""Business logic only: no network, no model library. The client comes in as an argument."""
import re
from importlib.resources import files
from typing import Protocol

from pydantic import ValidationError

from .models import Ticket

PROMPT = files("kaveri_support").joinpath("prompts/triage.txt").read_text()
ORDER = re.compile(r"KH-[0-9]{4}-[0-9]{5}")
FALLBACK = Ticket(intent="other", urgency=3, summary="Needs a person.")


class ModelClient(Protocol):
    def complete(self, system: str, user: str) -> str: ...


def parse(text: str) -> Ticket:
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("no JSON object in the reply")
    return Ticket.model_validate_json(text[start : end + 1])


def triage(message: str, client: ModelClient) -> tuple[Ticket, bool]:
    found = ORDER.search(message)  # code reads the order number, not the model
    order_id = found.group() if found else None
    user = message
    for _ in range(2):
        try:
            ticket = parse(client.complete(PROMPT, user))
        except TimeoutError:
            break
        except (ValueError, ValidationError) as e:
            user = f"{message}\\n\\nYour last reply was not valid: {str(e)[:200]}. Reply with the JSON only."
            continue
        return ticket.model_copy(update={"order_id": order_id}), False
    return FALLBACK.model_copy(update={"order_id": order_id}), True


def route(t: Ticket) -> str:
    if t.intent == "complaint" and t.urgency >= 4:
        return "senior agent, within 1 hour"
    if t.intent == "where_is_order" and t.order_id:
        return "tracking bot"
    return "returns desk" if t.intent == "return" else "general queue"
''',
"src/kaveri_support/clients.py": '''
"""The only module that talks to a model."""
import os
from typing import Any


class LocalModel:
    def __init__(self) -> None:
        from llama_cpp import Llama

        path = os.path.join(os.environ.get("LAB_MODELS", "models"), "qwen3-0.6b-q4.gguf")
        self.llm: Any = Llama(path, n_ctx=2048, n_threads=2, verbose=False, seed=0)

    def complete(self, system: str, user: str) -> str:
        msgs = [{"role": "system", "content": system}, {"role": "user", "content": user + " /no_think"}]
        r = self.llm.create_chat_completion(msgs, max_tokens=120, temperature=0, seed=0)
        return str(r["choices"][0]["message"]["content"]).split("</think>")[-1]
''',
"tests/cassette.py": '''
import hashlib
import json
import os


class Cassette:
    """Record replies when RECORD=1; otherwise replay them, failing if a request was never recorded."""

    def __init__(self, path, make_client):
        self.path, self.make, self.client = path, make_client, None
        self.tape = {}
        if os.path.exists(path):
            with open(path) as f:
                self.tape = json.load(f)

    def complete(self, system, user):
        key = hashlib.sha256((system + "\\0" + user).encode()).hexdigest()[:16]
        if os.environ.get("RECORD") == "1":
            self.client = self.client or self.make()
            self.tape[key] = self.client.complete(system, user)
            with open(self.path, "w") as f:
                json.dump(self.tape, f, indent=1)
        if key not in self.tape:
            raise KeyError(f"not recorded: {key}; run with RECORD=1")
        return self.tape[key]
''',
"tests/unit/test_triage.py": '''
from kaveri_support.models import Ticket
from kaveri_support.triage import FALLBACK, route, triage

OK = '{"intent": "complaint", "urgency": 4, "summary": "Torn cushion."}'


class Fake:
    def __init__(self, *replies):
        self.replies, self.calls = list(replies), []

    def complete(self, system, user):
        self.calls.append(user)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def test_good_reply_and_order_number_from_code():
    t, review = triage("Torn sofa, KH-2026-15151", Fake(OK))
    assert t.intent == "complaint" and t.order_id == "KH-2026-15151" and not review


def test_one_repair_then_fallback():
    assert triage("m", Fake("x", OK))[0].urgency == 4
    assert triage("m", Fake("x", "y")) == (FALLBACK, True)


def test_timeout_keeps_the_order_number():
    t, review = triage("KH-2026-15151 broken", Fake(TimeoutError()))
    assert review and t.order_id == "KH-2026-15151"


def test_routes():
    assert route(Ticket(intent="complaint", urgency=5, summary="s")).startswith("senior")
    assert route(Ticket(intent="where_is_order", urgency=1, summary="s")) == "general queue"
''',
"tests/evals/test_intent.py": '''
import json
import os

import pytest
from cassette import Cassette

from kaveri_support.triage import triage

HERE = os.path.dirname(__file__)


@pytest.mark.eval
def test_intent_accuracy():
    from kaveri_support.clients import LocalModel

    with open(os.path.join(HERE, "data.jsonl")) as f:
        rows = [json.loads(line) for line in f]
    model = Cassette(os.path.join(HERE, "cassette.json"), LocalModel)
    got = [triage(r["message"], model)[0] for r in rows]
    assert all(g.order_id == r["order_id"] for g, r in zip(got, rows, strict=True))  # code: exact
    acc = sum(g.intent == r["intent"] for g, r in zip(got, rows, strict=True)) / len(rows)
    print(f"\\nintent accuracy {acc:.0%} on {len(rows)}")
    assert acc >= 0.5  # the model: a rate with a threshold
''',
}
for path, text in FILES.items():
    p = os.path.join(ROOT, path); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(textwrap.dedent(text).lstrip())
with open(f"{ROOT}/tests/evals/data.jsonl", "w") as f:
    for m, intent, oid in MESSAGES[1::4]: f.write(__import__("json").dumps({"message": m, "intent": intent, "order_id": oid}) + "\n")
for d, _, fs in sorted(os.walk(ROOT)):
    depth = d[len(ROOT):].count(os.sep); print("  " * depth + (os.path.basename(d) or "kaveri-support") + "/")
    for f in sorted(fs): print("  " * (depth + 1) + f)
def run(*cmd, **env):
    t0 = time.perf_counter(); out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env={**os.environ, **env})
    last = [l for l in (out.stdout + out.stderr).strip().splitlines() if l.strip()]; return (last[-1] if last else ""), time.perf_counter() - t0, out.stdout
print()
for label, cmd, env in (("ruff check", ["ruff", "check", "."], {}), ("mypy --strict src", ["mypy", "src"], {}), ("mypy again, cached", ["mypy", "src"], {}),
                        ("unit tests (not eval)", [sys.executable, "-m", "pytest", "-m", "not eval"], {}),
                        ("eval, recording once", [sys.executable, "-m", "pytest", "-m", "eval", "-s"], {"RECORD": "1"}),
                        ("eval, replayed", [sys.executable, "-m", "pytest", "-m", "eval", "-s"], {})):
    last, t, out = run(*cmd, **env); acc = next((l.strip() for l in out.splitlines() if "intent accuracy" in l), "")
    print(f"{label:24} {t:5.1f} s   {last}" + (f"   ({acc})" if acc else ""))
core = open(f"{ROOT}/src/kaveri_support/triage.py").read()
print(f"\nthe core imports no model or network library: {not any(w in core for w in ('llama_cpp', 'httpx', 'requests', 'openai', 'clients'))}")
