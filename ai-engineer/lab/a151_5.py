# Purpose: retraining by itself, every week. In week 6 the export breaks: “came back” is empty and arrives as 0 for most people. Without a check the new model goes live at once. With three checks it doesn't.
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from churn import people
fit = lambda X, y: GradientBoostingClassifier(n_estimators=40, max_depth=3, random_state=0).fit(X, y)
def week(w): X, y = people(2500, 50 + w); return (X, np.where(np.random.default_rng(w).random(len(y)) < .7, 0, y)) if w == 6 else (X, y)
def checks(new, live, X, y, gold):
    s = y.mean(); L = [("share of “comes back” between 45 and 75%", .45 < s < .75, f"{s:.0%}"), ("not worse on the fixed exam", new.score(*gold) > live.score(*gold) - .01, f"{new.score(*gold):.1%} against {live.score(*gold):.1%}"), ("fewer than 15% of decisions change", (c := (new.predict(gold[0]) != live.predict(gold[0])).mean()) < .15, f"{c:.0%}")]; return L
if __name__ == "__main__":
    gold = people(4000, 7); T = people(20_000, 99); a = b = fit(*people(2500, 1)); print("week | without checks | with checks | what happened")
    for w in range(1, 9):
        X, y = week(w); n = fit(X, y); L = checks(n, b, X, y, gold); a = n; ok = all(o for _, o, _ in L); b = n if ok else b; print(f"{w:4} | {a.score(*T):14.1%} | {b.score(*T):11.1%} | " + ("new one live" if ok else "stopped: " + "; ".join(f"{t} ({v})" for t, o, v in L if not o)))
    print("\nweek 7 repairs itself without checks too, but by then a week of wrong decisions has gone out. The first check would have been enough: it only looks at the data")
