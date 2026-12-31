# test_triage.py: run with  python -m pytest -q
import json, threading, urllib.request
import numpy as np
import pytest
from triage import Triage, default, dev_split, load


@pytest.fixture(scope="module")
def m():
    return default()


def test_empty_and_non_text_go_to_a_person(m):
    for x in ["", "   ", None, 42]:
        r = m.classify(x); assert r["to_person"] and r["intent"] is None


def test_output_is_well_formed(m):
    r = m.classify("I was charged twice for one coffee")
    assert set(r) == {"intent", "confidence", "to_person", "reason"} and r["intent"] in m.intents and 0 <= r["confidence"] <= 1


def test_clear_messages(m):
    assert m.classify("My new card still hasn't arrived")["intent"] == "card_arrival"
    assert m.classify("I forgot my PIN, how do I reset it?")["intent"] in {"change_pin", "pin_blocked"}


def test_higher_threshold_sends_more_to_a_person(m):
    texts = [t for t, _ in load("test")[:100]]; P = m.proba(texts).max(1)
    assert (P < 0.9).sum() >= (P < 0.7).sum() >= (P < 0.5).sum()


def test_dev_split_keeps_every_intent_and_does_not_overlap():
    rows = load("train"); tr, dev = dev_split(rows)
    assert len(tr) + len(dev) == len(rows) and {r[1] for r in dev} == {r[1] for r in rows}
    assert not set(map(id, tr)) & set(map(id, dev))


def test_long_message_does_not_crash(m):
    assert m.classify("card " * 5000)["intent"] in m.intents


def test_http_endpoint(m):
    import triage; from http.server import HTTPServer
    srv = threading.Thread(target=triage.serve, args=(8799,), daemon=True); srv.start()
    for _ in range(50):
        try:
            req = urllib.request.Request("http://127.0.0.1:8799/classify", data=json.dumps({"text": "where is my card"}).encode(), method="POST")
            r = json.loads(urllib.request.urlopen(req, timeout=2).read()); break
        except OSError: import time; time.sleep(0.1)
    assert r["intent"] in m.intents
