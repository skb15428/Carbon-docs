# Purpose: the model can't be reached for 40 minutes. What does the shop do? Nothing (“error”), everybody gets a yes, one rule copied from the model, or the last value from the cache? The same 20,000 customers.
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier, export_text
from churn import NAMES, people
if __name__ == "__main__":
    X, y = people(8000, 1); m = GradientBoostingClassifier(n_estimators=60, max_depth=3, random_state=0).fit(X, y); T, t = people(20_000, 2); r = np.random.default_rng(0)
    small = DecisionTreeClassifier(max_depth=1, random_state=0).fit(X, m.predict(X)); old = np.where(r.random(len(t)) < .7, m.predict(T * np.where(np.arange(6) == 1, r.uniform(.7, 1.1, (len(t), 1)), 1)), small.predict(T))          # 70% are in the cache, with values from yesterday
    print("what the shop does without the model    | right"); [print(f"{n:40}| {v:.1%}") for n, v in (("(with the model)", (m.predict(T) == t).mean()), ("everybody yes", (t == 1).mean()), ("everybody no", (t == 0).mean()), ("one rule, copied from the model", (small.predict(T) == t).mean()), ("yesterday's answer, otherwise the rule", (old == t).mean()))]
    print("\nthe rule (a tree with a single question that learnt from the model):\n" + export_text(small, feature_names=NAMES).replace("class: 1", "→ comes back").replace("class: 0", "→ doesn't"))
