# Purpose: the simplest thing that might do. Sort 72 real-looking mails into six departments: a list of words, a small classic model, and a language model. All three really run. What's the third worth?
import re, time, numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from inbox import MAIL, DEP, sort
from lab import embed
T, Y = [t for t, _ in MAIL], np.array([k for _, k in MAIL])
RULE = {"spares": r"filter|jar|seal|lid|spare|blade|gasket", "billing": r"invoice|paid|payment|gst|charged|bill|receipt", "delivery": r"parcel|deliver|address|courier|arrive on|tracking", "technology": r"error|how do i|doesn't|won't|noise|turn on|blink|setting", "returns": r"return|send (it|them) back|broken|dent|wrong|scratch|exchange"}
def rule(t): return next((k for k, p in RULE.items() if re.search(p, t, re.I)), "returns")
if __name__ == "__main__":
    cv = StratifiedKFold(6, shuffle=True, random_state=0); R = {}
    t = time.time(); R["list of words, 20 minutes' work"] = [rule(x) for x in T], (time.time() - t) / len(T), 0
    t = time.time(); R["word counts + classic model"] = cross_val_predict(make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(C=20, max_iter=2000)), T, Y, cv=cv), (time.time() - t) / len(T) / 6, 0
    E = embed(T); R["embeddings + classic model"] = cross_val_predict(LogisticRegression(C=20, max_iter=2000), E, Y, cv=cv), .012, .0002
    R["language model, only the names"] = [sort(x)[0] for x in T], 1.0, .03
    shown = [i for k in DEP for i in np.where(Y == k)[0][:2]]; rest = [i for i in range(len(T)) if i not in shown]; ex = [(T[i], Y[i]) for i in shown]; few = np.mean([sort(T[i], ex)[0] == Y[i] for i in rest])
    print("way                              | right of 72 | ₹ per 1,000"); [print(f"{n:32} | {np.mean(np.array(p) == Y):11.0%} | {c * 1000:.1f}") for n, (p, s, c) in R.items()]
    print(f"{'language model + 12 examples':32} | {few:11.0%} | 75.0   (on the other 60)")
    best = np.array(R["embeddings + classic model"][0]); lm = np.array(R["language model, only the names"][0]); print("\nper department, embeddings / language model:"); [print(f"   {k:11} {np.mean(best[Y == k] == k):4.0%} / {np.mean(lm[Y == k] == k):.0%}") for k in DEP]
