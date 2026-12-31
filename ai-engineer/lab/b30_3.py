# Purpose: recorded responses: a recorder sits between triage() and the model. In record mode it calls the real model and saves each reply under a hash of the exact request; in replay mode tests get the saved replies in milliseconds, and a changed prompt fails loudly instead of silently testing old behaviour.
import datetime as dt, hashlib, json, os, tempfile, time
from b30_1 import PROMPT
from b30_2 import triage
from tickets import MESSAGES
class Missing(KeyError): pass
class Recorder:
    def __init__(self, client, path, mode, model="qwen3-0.6b-q4"):
        self.client, self.path, self.mode, self.model = client, path, mode, model
        self.tape = json.load(open(path)) if os.path.exists(path) else {"model": model, "recorded": str(dt.date.today()), "replies": {}}
    def key(self, system, user): return hashlib.sha256(json.dumps([self.model, system, user, {"temperature": 0, "max_tokens": 120}]).encode()).hexdigest()[:16]
    def complete(self, system, user):
        k = self.key(system, user)
        if self.mode == "replay":
            if k not in self.tape["replies"]: raise Missing(f"no recording for this request ({k}): the prompt or the message changed; record again on purpose")
            return self.tape["replies"][k]["reply"]
        reply = self.client.complete(system, user)
        self.tape["replies"][k] = {"user": user[:80], "reply": reply}; json.dump(self.tape, open(self.path, "w"), indent=1)
        return reply
class Local:
    def complete(self, system, user):
        from lab import llm
        r = llm().create_chat_completion([{"role": "system", "content": system}, {"role": "user", "content": user + " /no_think"}], max_tokens=120, temperature=0, seed=0)
        return r["choices"][0]["message"]["content"].split("</think>")[-1]
tape = os.path.join(tempfile.mkdtemp(), "triage_cassette.json"); msgs = [m for m, _, _ in MESSAGES[::4]]
t0 = time.perf_counter(); rec = [triage(m, Recorder(Local(), tape, "record"))[0] for m in msgs]; t_rec = time.perf_counter() - t0
t0 = time.perf_counter(); rep = [triage(m, Recorder(None, tape, "replay"))[0] for m in msgs]; t_rep = time.perf_counter() - t0
print(f"record {len(msgs)} messages against the real model: {t_rec:.1f} s; cassette {os.path.getsize(tape) / 1024:.1f} KB")
print(f"replay the same {len(msgs)} in a test: {t_rep * 1e3:.1f} ms, {t_rec / t_rep:,.0f}× faster; identical tickets: {rec == rep}")
import b30_2
b30_2.PROMPT = PROMPT + " Be brief."                                          # someone edits the prompt that triage() sends
try: triage(msgs[0], Recorder(None, tape, "replay")); print("prompt changed: replay still passed (bad)")
except Missing as e: print(f"prompt changed by two words: replay refuses: {str(e)[1:60]}…")
meta = json.load(open(tape)); text = open(tape).read()
print(f"\nthe cassette says which model and when: {meta['model']}, recorded {meta['recorded']}; holds {len(meta['replies'])} replies")
print(f"no keys or headers in it: {not any(s in text for s in ('Bearer', 'api_key', 'Authorization'))}; the messages are invented, so no customer data either")
print(f"a saved reply: {' '.join(list(meta['replies'].values())[0]['reply'].split())[:110]}…")
