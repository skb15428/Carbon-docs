# Purpose: one question, one answer, and what happens in between. We put a tracer into the shop's assistant and look: which steps, in which order, how long did each take, what did it cost?
import numpy as np
from lab import ask, embed, llm, rerank
from rag import P, SYSTEM, TEXTS, V, sources
from tracing import Tracer, rupees, show
N = lambda t: len(llm().tokenize(t.encode()))
def model(T, name, prompt, system="", k=60):
    with T.step(name, "model", model="large") as d: a = ask(prompt, system, max_tokens=k); d.update(read=N(prompt + system), written=N(a), note=repr(a[:38])); return a
def find(T, q):
    with T.step(f"search “{q[:18]}…”", "search"):
        with T.step("question → vector", "embed", model="embed", read=N(q)): v = embed([q], kind="query")[0]
        with T.step("nearest 12", "index") as d: hits = np.argsort(-(V @ v))[:12]; d["note"] = P[hits[0]][0][:34]
        with T.step("sort anew (reranker)", "rerank") as d: s = rerank(q, [TEXTS[i] for i in hits]); hits = hits[np.argsort(-s)][:3]; d["note"] = P[hits[0]][0][:34]
        return [P[i] for i in hits]
def assistant(T, question):
    with T.step("answer a question", "agent", user="u-7550", prompt="chat-v8") as root:
        plan = model(T, "split the question", f"Split into at most two short search questions, one per line: {question}", k=40); H = []
        for q in [x.strip("-*0123456789. ") for x in plan.split("\n") if x.strip()][:2]: H += find(T, q)
        H = list(dict.fromkeys(H)); a = model(T, "write the answer", f"Sources:\n{sources(H)}\n\nQuestion: {question}\nAnswer in at most two short sentences.", SYSTEM)
        with T.step("check the numbers", "check") as d: import re; bad = [x for x in re.findall(r"\d+", a) if x not in sources(H)]; d["note"] = "all in the sources" if not bad else f"not in the sources: {bad}"
        root["note"] = "done"; return a
if __name__ == "__main__":
    llm(); embed(["x"]); T = Tracer(); q = "My mixer from three weeks ago is broken: can I still send it back, and what does collecting it cost?"; a = assistant(T, q); print("question:", q, "\nanswer:  ", a, f"\n\n{'step':32} | started | took      | tokens       | cost     | note"); show(T.spans)
    leaf = [d for d in T.spans if d["kind"] in ("model", "rerank", "embed", "index", "check")]; tot = sum(d["ms"] for d in leaf); print(f"\n{len(T.spans)} steps, ₹{sum(map(rupees, T.spans)):.4f}. Of the time: " + ", ".join(f"{k} {sum(d['ms'] for d in leaf if d['kind'] == k) / tot:.0%}" for k in ("model", "rerank", "embed", "index")))
