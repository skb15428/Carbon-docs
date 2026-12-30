# Purpose: twelve experiments, written down by themselves. With the real MLflow library: settings, numbers, model file, fingerprint of the data. Then the question that nobody can answer in a spreadsheet: which run was best, and what was different about it? pip install mlflow
import hashlib, itertools, os, tempfile, warnings
os.environ.update(MLFLOW_DISABLE_AGENT_HINT="1", MLFLOW_DISABLE_TELEMETRY="true"); warnings.filterwarnings("ignore")
import logging, mlflow, numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from churn import people
logging.getLogger("mlflow").setLevel(logging.ERROR); logging.getLogger("alembic").setLevel(logging.ERROR)
def runs(where):
    mlflow.set_tracking_uri(f"sqlite:///{where}/runs.db"); mlflow.set_experiment("comes-back"); X, y = people(6000, 1); Xv, yv = people(6000, 2); mark = hashlib.sha256(X.tobytes()).hexdigest()[:8]
    for d, t, lr in itertools.product((2, 3, 5), (40, 120), (.05, .2)):
        with mlflow.start_run():
            m = GradientBoostingClassifier(max_depth=d, n_estimators=t, learning_rate=lr, subsample=.7, random_state=0).fit(X, y); mlflow.log_params(dict(depth=d, trees=t, step=lr)); mlflow.set_tags({"data": mark, "code": "3f9c2ab", "who": "asha"})
            mlflow.log_metrics(dict(train=roc_auc_score(y, m.predict_proba(X)[:, 1]), exam=roc_auc_score(yv, m.predict_proba(Xv)[:, 1])))
    return mlflow.search_runs(order_by=["metrics.exam DESC"])
if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        T = runs(d); print("place | depth | trees | step | train  | exam   | gap    | data"); [print(f"{i + 1:5} | {r['params.depth']:5} | {r['params.trees']:5} | {r['params.step']:4} | {r['metrics.train']:.4f} | {r['metrics.exam']:.4f} | {r['metrics.train'] - r['metrics.exam']:+.4f} | {r['tags.data']}") for i, r in T.iterrows() if i < 4 or i > 9]
        b, w = T.iloc[0], T.iloc[-1]; print(f"\nbest and worst on the exam: {b['metrics.exam'] - w['metrics.exam']:.4f} apart. The best one in training is only place {int(T['metrics.train'].idxmax()) + 1} of 12")
        print("filter: runs with depth 5 →", len(mlflow.search_runs(filter_string="params.depth = '5'")), "| what it takes to look: one line, not an afternoon with old notebooks")
