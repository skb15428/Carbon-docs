# Purpose: step 2: the evals a reviewer expects in a take-home: one command that scores a baseline and the model on the untouched test set with a 95% range, the routing to people, the worst intents and confusions and the speed; then the two side experiments, a second embedding model and a small LLM as a fallback, scored the same way.
import os, re, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "takehome")); sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, "takehome"))
import eval as ev, lab
from sklearn.linear_model import LogisticRegression
from triage import default, dev_split, load
ev.main()                                                                     # the one command:  python eval.py
rows, test = load("train"), load("test"); tr, dev = dev_split(rows); y = np.array([r[1] for r in test])
texts = [r[0] for r in rows]; pos = {id(r): i for i, r in enumerate(rows)}
print("\nside experiment 1: a second embedding model, settings chosen on dev the same way")
for name in ("minilm", "bge"):
    V = lab.embed(texts, model=name, batch=64); T = lab.embed([r[0] for r in test], model=name, batch=64)
    a = lambda C: (LogisticRegression(C=C, max_iter=3000).fit(V[[pos[id(r)] for r in tr]], [r[1] for r in tr]).predict(V[[pos[id(r)] for r in dev]]) == np.array([r[1] for r in dev])).mean()
    C = max((1, 10, 50), key=a); acc = (LogisticRegression(C=C, max_iter=3000).fit(V, [r[1] for r in rows]).predict(T) == y).mean()
    s = time.perf_counter(); lab._run(name, [r[0] for r in test[:512]], 64); ms = (time.perf_counter() - s) * 1000 / 512
    mb = os.path.getsize(f"{lab.DIR}/{name}/model.onnx") / 1e6
    print(f"  {name:7} C={C:<3} test accuracy {acc:.1%}   embedding {ms:.1f} ms a message in batches   model file {mb:.0f} MB")
print("\nside experiment 2: a 0.6B LLM picks from the classifier's top 5, for messages below the threshold")
m = default(); P = m.proba([r[0] for r in test]); I = np.array(m.intents); top = P.argsort(1)[:, ::-1]; low = np.where(P.max(1) < m.threshold)[0]
print(f"  right intent among the top 5: {np.mean([y[i] in I[top[i, :5]] for i in range(len(y))]):.1%} of all test messages; {len(low)} below the threshold {m.threshold}")
S = np.random.default_rng(0).choice(low, 60, replace=False); ok_c = ok_l = 0; s = time.perf_counter()
for i in S:
    opts = [I[j].replace("_", " ") for j in top[i, :5]]
    q = f'A bank customer wrote: "{test[i][0].strip()}"\nWhich topic is it about? Answer with the number only.\n' + "\n".join(f"{k + 1}. {o}" for k, o in enumerate(opts))
    d = re.search(r"[1-5]", lab.ask(q, max_tokens=4)); k = int(d[0]) - 1 if d else 0
    ok_l += I[top[i, k]] == y[i]; ok_c += I[top[i, 0]] == y[i]
print(f"  on 60 of them: the classifier's first choice right {ok_c}, the LLM's pick right {ok_l}; the LLM adds {(time.perf_counter() - s) / 60:.2f} s a message on this CPU")
print("  no gain for the time, so it isn't in the shipped service; a larger model is the next thing to try, scored on these same 60")
