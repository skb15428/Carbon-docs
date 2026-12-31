# eval.py: the whole evaluation in one command:  python eval.py
# Settings are chosen on a dev split of the training data; the test set is scored once, at the end. Writes results.json.
import json, time
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from triage import Triage, choose, dev_split, embed, load


def wilson(k, n, z=1.96):
    """95% range for a share k/n (Wilson score interval)."""
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** .5 / d
    return c - h, c + h


def score(name, y, pred):
    k = int((pred == y).sum()); lo, hi = wilson(k, len(y))
    return {"model": name, "accuracy": round(k / len(y), 4), "range": [round(lo, 4), round(hi, 4)], "macro_f1": round(f1_score(y, pred, average="macro"), 4)}


def tfidf_baseline(train, dev, test):
    best = None
    for C in (1, 10, 50):                                                     # chosen on dev, like the main model
        v = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True); m = LogisticRegression(C=C, max_iter=3000).fit(v.fit_transform([r[0] for r in train]), [r[1] for r in train])
        a = (m.predict(v.transform([r[0] for r in dev])) == np.array([r[1] for r in dev])).mean()
        if best is None or a > best[0]: best = (a, C)
    rows = train + dev; v = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    m = LogisticRegression(C=best[1], max_iter=3000).fit(v.fit_transform([r[0] for r in rows]), [r[1] for r in rows])
    return m.predict(v.transform([r[0] for r in test]))


def main():
    rows, test = load("train"), load("test"); train, dev = dev_split(rows); y = np.array([r[1] for r in test])
    out = {"data": {"train": len(train), "dev": len(dev), "test": len(test), "intents": len(set(y))}}
    C, th = choose(train, dev); out["settings"] = {"C": C, "threshold": th}
    out["scores"] = [score("TF-IDF + logistic regression (baseline)", y, tfidf_baseline(train, dev, test))]
    m = Triage(C, th).fit(rows); P = m.proba([r[0] for r in test]); I = np.array(m.intents); pred = I[P.argmax(1)]; conf = P.max(1)
    out["scores"].append(score("MiniLM vectors + logistic regression", y, pred))
    auto = conf >= th
    out["routing"] = {"threshold": th, "automatic_share": round(float(auto.mean()), 4), "automatic_accuracy": round(float((pred[auto] == y[auto]).mean()), 4),
                      "to_person": int((~auto).sum()), "wrong_but_confident": int(((pred != y) & auto).sum())}
    f1 = f1_score(y, pred, average=None, labels=m.intents)
    out["worst_intents"] = [[m.intents[i], round(float(f1[i]), 3)] for i in np.argsort(f1)[:3]]
    out["top_confusions"] = [[a, b, n] for (a, b), n in Counter((a, b) for a, b in zip(y, pred) if a != b).most_common(3)]
    texts = [r[0] for r in test[:200]]; m.classify(texts[0]); ms = []
    for t in texts: s = time.perf_counter(); m.classify(t); ms.append((time.perf_counter() - s) * 1000)
    out["latency_ms"] = {"p50": round(float(np.percentile(ms, 50)), 1), "p95": round(float(np.percentile(ms, 95)), 1)}
    json.dump(out, open("results.json", "w"), indent=1)
    print(f"data: {out['data']}   settings chosen on dev: C={C}, threshold={th}")
    print(f"{'model':42}{'accuracy':>9}{'95% range':>16}{'macro F1':>10}")
    for s in out["scores"]: print(f"{s['model']:42}{s['accuracy']:9.1%}   {s['range'][0]:.1%}–{s['range'][1]:.1%}{s['macro_f1']:10.3f}")
    r = out["routing"]; print(f"routing at {th}: {r['automatic_share']:.1%} answered automatically, {r['automatic_accuracy']:.1%} of those right; {r['to_person']} to a person; {r['wrong_but_confident']} wrong but confident")
    print("worst intents (F1):", ", ".join(f"{a} {b}" for a, b in out["worst_intents"]))
    print("top confusions (true → predicted):", "; ".join(f"{a} → {b} ×{n}" for a, b, n in out["top_confusions"]))
    print(f"latency per message on this CPU: p50 {out['latency_ms']['p50']} ms, p95 {out['latency_ms']['p95']} ms")


if __name__ == "__main__":
    main()
