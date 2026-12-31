# Purpose: step 3: every training run written down: settings, the data's fingerprint, the scores, the model itself. Six runs with different settings; then the best one is found by a query, not by memory, and given the name "candidate".
import hashlib, logging, os, warnings
os.environ.update(MLFLOW_DISABLE_TELEMETRY="true", DO_NOT_TRACK="1")          # nothing sent anywhere
import numpy as np, lightgbm as lgb, mlflow
from sklearn.metrics import average_precision_score as ap, roc_auc_score as auc
from b18_2 import data, top10
warnings.filterwarnings("ignore"); [logging.getLogger(n).setLevel(logging.ERROR) for n in ("mlflow", "mlflow.agent", "alembic")]; os.environ["MLFLOW_LOGGING_LEVEL"] = "ERROR"
URI = "sqlite:////tmp/mlflow.db"
if __name__ == "__main__":
    os.path.exists("/tmp/mlflow.db") and os.remove("/tmp/mlflow.db"); mlflow.set_tracking_uri(URI); mlflow.set_experiment("returns"); raw, X, y, old = data(); fp = hashlib.sha256(raw.to_csv(index=False).encode()).hexdigest()[:10]
    for leaves, lr, trees in ((7, .05, 300), (15, .05, 300), (31, .05, 300), (63, .05, 300), (31, .2, 300), (31, .02, 1000)):
        with mlflow.start_run(run_name=f"leaves{leaves}-lr{lr}-trees{trees}"):
            m = lgb.LGBMClassifier(n_estimators=trees, learning_rate=lr, num_leaves=leaves, min_child_samples=40, subsample=.8, subsample_freq=1, colsample_bytree=.8, random_state=0, verbose=-1).fit(X[old], y[old]); s = m.predict_proba(X[~old])[:, 1]
            mlflow.log_params({"num_leaves": leaves, "learning_rate": lr, "n_estimators": trees, "data": fp, "train": "Jan-Apr", "test": "May-Jun"}); mlflow.log_metrics({"auc": auc(y[~old], s), "pr_auc": ap(y[~old], s), "top10": top10(y[~old], s), "train_auc": auc(y[old], m.predict_proba(X[old])[:, 1])})
            mlflow.lightgbm.log_model(m.booster_, name="model", input_example=X[old].head(2))
    runs = mlflow.search_runs(order_by=["metrics.pr_auc DESC"]); print(runs[["tags.mlflow.runName", "metrics.train_auc", "metrics.auc", "metrics.pr_auc", "metrics.top10"]].round(3).to_string(index=False))
    best = runs.iloc[0]; v = mlflow.register_model(f"runs:/{best.run_id}/model", "returns-model"); mlflow.MlflowClient().set_registered_model_alias("returns-model", "candidate", v.version); print(f"\nbest by PR-AUC: {best['tags.mlflow.runName']}, registered as returns-model version {v.version}, alias “candidate”; data fingerprint {fp}")
