# Purpose: the registry: a model gets a name, a version number, and nicknames such as “champion” and “challenger”. The app asks for the nickname. Real MLflow: register three versions, switch over, go back. Nothing in the app changes.
import os, tempfile, warnings
os.environ.update(MLFLOW_DISABLE_AGENT_HINT="1", MLFLOW_DISABLE_TELEMETRY="true"); warnings.filterwarnings("ignore")
import logging, mlflow, numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from churn import people
logging.getLogger("mlflow").setLevel(logging.CRITICAL); logging.getLogger("alembic").setLevel(logging.ERROR)
class Scorer(mlflow.pyfunc.PythonModel):          # what goes into the registry: model AND threshold, for the two belong together
    def __init__(s, m, limit): s.m, s.limit = m, limit
    def predict(s, context, model_input: np.ndarray): return (s.m.predict_proba(np.asarray(model_input))[:, 1] > s.limit).astype(int)
if __name__ == "__main__":
    XT, yT = people(20_000, 99); C = mlflow.MlflowClient
    with tempfile.TemporaryDirectory() as d:
        mlflow.set_tracking_uri(f"sqlite:///{d}/m.db"); mlflow.set_experiment(experiment_id=mlflow.create_experiment("shop", artifact_location=f"file://{d}/files")); c = C()
        for depth, n, limit in ((2, 2000, .5), (3, 6000, .5), (3, 6000, .8)):
            with mlflow.start_run(): m = GradientBoostingClassifier(max_depth=depth, n_estimators=60, random_state=0).fit(*people(n, 1)); info = mlflow.pyfunc.log_model(name="model", python_model=Scorer(m, limit), registered_model_name="comes-back"); c.set_model_version_tag("comes-back", info.registered_model_version, "threshold", str(limit))
        app = lambda: mlflow.pyfunc.load_model("models:/comes-back@champion").predict(XT); say = lambda t: print(f"{t:46} → version {c.get_model_version_by_alias('comes-back', 'champion').version}, right in {(app() == yT).mean():.1%}, “comes back” for {app().mean():.0%}")
        c.set_registered_model_alias("comes-back", "champion", 1); say("start")
        c.set_registered_model_alias("comes-back", "challenger", 2); say("version 2 waits as challenger"); c.set_registered_model_alias("comes-back", "champion", 2); say("champion → 2")
        c.set_registered_model_alias("comes-back", "champion", 3); say("champion → 3 (somebody changed the threshold)"); c.set_registered_model_alias("comes-back", "champion", 2); say("back, one line")
        print("\nthe app's line the whole time: load_model(\"models:/comes-back@champion\")")
