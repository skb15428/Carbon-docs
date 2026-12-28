# Purpose: semantic chunking: cut where the subject changes. Two texts without headings, whose true borders we know: long articles (15 sentences per subject) and short rules (2 to 3 sentences). Does cutting at the largest jumps in meaning find the borders?
import re, numpy as np
from pydoc_data.topics import topics
from a61_1 import docs
from lab import embed
def sentences(t): return [x.strip() for x in re.split(r"(?<=[.?!])\s+", t) if len(x.strip()) > 2]
def join(parts): S, true = [], set(); [(true.add(len(S)), S.extend(p)) for p in parts]; return S, true - {0}
articles = [s for t in topics.values() if len(s := [x for x in sentences(re.sub(r"\s+", " ", t)) if 30 < len(x) < 300]) >= 15]
texts = {"long articles": join([a[:15] for a in articles[:25]]), "short rules": join([sentences(sec.split("\n", 1)[1]) for n in ("returns-2026", "damaged", "payment", "gift-cards", "account", "installation", "business", "privacy") for sec in ("\n" + docs[n][1]).split("\n## ") if sec.strip()])}
for name, (S, true) in texts.items():
    V, N, k = embed(S, "minilm"), len(S), len(true); print(f"\n{name}: {N} sentences, {k} true borders. Found (of {k}), if you make {k} cuts:")
    unit = lambda v: v / np.linalg.norm(v); even = {round(i * N / (k + 1)) for i in range(1, k + 1)}
    print(f"  by chance {k * k / (N - 1):4.0f}")
    for w in (1, 3, 6):                                                       # compare the w sentences before with the w sentences after
        jump = np.array([0] + [1 - unit(V[max(0, i - w):i].mean(0)) @ unit(V[i:i + w].mean(0)) for i in range(1, N)]); cuts = []
        for i in np.argsort(-jump):
            if len(cuts) < k and all(abs(i - c) >= min(w, N // k - 1) for c in cuts): cuts.append(int(i))                                                    # not two cuts side by side
        print(f"  at the largest jumps, {w} sentence{'s' if w > 1 else ' '} before and after: {len(set(cuts) & true):3} exactly, {sum(any(abs(c - t) <= 1 for c in cuts) for t in true):3} within one sentence")
