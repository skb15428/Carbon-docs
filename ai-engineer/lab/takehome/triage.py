# triage.py: routes a bank customer's message to one of 77 intents, and sends it to a person when the model is unsure.
# Model: MiniLM sentence vectors (ONNX, CPU) + logistic regression, trained on data/train.csv (Banking77, CC BY 4.0).
# Use:  python triage.py "my card still hasn't arrived"      -> JSON with intent, confidence, to_person
#       python triage.py --serve 8000                        -> POST {"text": "..."} to http://localhost:8000/classify
import csv, hashlib, json, os, pickle, sys
import numpy as np
from sklearn.linear_model import LogisticRegression

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.environ.get("LAB_MODELS", os.path.join(HERE, "models"))          # folder holding minilm/model.onnx and minilm/tokenizer.json
CACHE = os.path.join(HERE, ".cache")
MAX_CHARS = 2000                                                              # longer messages are cut; the model reads at most 512 tokens anyway


def load(split):
    """Rows of (text, intent) from data/train.csv or data/test.csv."""
    with open(os.path.join(HERE, "data", f"{split}.csv"), newline="", encoding="utf8") as f:
        return [(r["text"], r["category"]) for r in csv.DictReader(f)]


def dev_split(rows, share=0.1, seed=0):
    """Hold out a share of each intent from the training rows, for choosing settings. The test set is only for the final score."""
    rng = np.random.default_rng(seed); by = {}
    for r in rows: by.setdefault(r[1], []).append(r)
    train, dev = [], []
    for k in sorted(by):
        g = by[k]; idx = rng.permutation(len(g)); n = max(1, round(share * len(g)))
        dev += [g[i] for i in idx[:n]]; train += [g[i] for i in idx[n:]]
    return train, dev


_session = {}
def embed(texts, batch=64):
    """One unit-length 384-number vector per text (mean of MiniLM's token vectors). Kept in .cache, so a second run is quick."""
    texts = [t[:MAX_CHARS] for t in texts]
    key = os.path.join(CACHE, "minilm-" + hashlib.md5("\n".join(texts).encode()).hexdigest() + ".npy")
    if os.path.exists(key): return np.load(key)
    if not _session:
        import onnxruntime as ort; from tokenizers import Tokenizer
        o = ort.SessionOptions(); o.intra_op_num_threads = 2; o.log_severity_level = 3
        _session["s"] = ort.InferenceSession(os.path.join(MODELS, "minilm", "model.onnx"), o, providers=["CPUExecutionProvider"])
        t = Tokenizer.from_file(os.path.join(MODELS, "minilm", "tokenizer.json")); t.enable_truncation(512); t.enable_padding(pad_id=0); _session["t"] = t
    s, t = _session["s"], _session["t"]; names = {i.name for i in s.get_inputs()}; out = []
    for i in range(0, len(texts), batch):
        e = t.encode_batch(texts[i:i + batch])
        f = {"input_ids": [x.ids for x in e], "attention_mask": [x.attention_mask for x in e], "token_type_ids": [x.type_ids for x in e]}
        f = {k: np.array(v, dtype=np.int64) for k, v in f.items() if k in names}
        h = s.run(None, f)[0]; m = f["attention_mask"][..., None]; out.append((h * m).sum(1) / m.sum(1))
    v = np.concatenate(out); v = (v / np.linalg.norm(v, axis=1, keepdims=True)).astype(np.float32)
    if len(texts) > 50: os.makedirs(CACHE, exist_ok=True); np.save(key, v)      # cache data sets, not single requests
    return v


class Triage:
    def __init__(self, C=10.0, threshold=0.5):
        self.C, self.threshold = C, threshold

    def fit(self, rows):
        self.model = LogisticRegression(C=self.C, max_iter=3000).fit(embed([r[0] for r in rows]), [r[1] for r in rows])
        self.intents = list(self.model.classes_); return self

    def proba(self, texts):
        return self.model.predict_proba(embed(texts))

    def classify(self, text):
        """{'intent', 'confidence', 'to_person', 'reason'}. Empty or non-text input always goes to a person."""
        if not isinstance(text, str) or not text.strip():
            return {"intent": None, "confidence": 0.0, "to_person": True, "reason": "empty message"}
        p = self.proba([text])[0]; i = int(p.argmax()); c = float(p[i])
        return {"intent": self.intents[i], "confidence": round(c, 3), "to_person": c < self.threshold,
                "reason": "low confidence" if c < self.threshold else "confident"}


def choose(train, dev, Cs=(1, 10, 50), thresholds=(0.3, 0.5, 0.7, 0.9), target=0.97):
    """Pick C by dev accuracy, then the lowest threshold whose automatic answers are at least `target` right on dev."""
    best = max(Cs, key=lambda C: (Triage(C).fit(train).model.predict(embed([r[0] for r in dev])) == np.array([r[1] for r in dev])).mean())
    m = Triage(best).fit(train); P = m.proba([r[0] for r in dev]); y = np.array([r[1] for r in dev]); pred = np.array(m.intents)[P.argmax(1)]; conf = P.max(1)
    ok = [t for t in thresholds if (pred[conf >= t] == y[conf >= t]).mean() >= target]
    return best, (ok[0] if ok else thresholds[-1])


_ready = {}
def default():
    """The shipped model: settings chosen on the dev split, then trained on all training rows."""
    if "m" not in _ready:
        path = os.path.join(CACHE, "model.pkl")                                # trained once (about a minute), then loaded in well under a second
        if os.path.exists(path):
            with open(path, "rb") as f: _ready["m"] = pickle.load(f)
        else:
            rows = load("train"); tr, dev = dev_split(rows); C, th = choose(tr, dev)
            _ready["m"] = Triage(C, th).fit(rows); os.makedirs(CACHE, exist_ok=True)
            with open(path, "wb") as f: pickle.dump(_ready["m"], f)
    return _ready["m"]


def serve(port):
    from http.server import BaseHTTPRequestHandler, HTTPServer
    m = default()
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            try: text = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}").get("text")
            except ValueError: text = None
            body = json.dumps(m.classify(text)).encode(); self.send_response(200 if self.path == "/classify" else 404)
            self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(body)
        def log_message(self, *a): pass
    HTTPServer(("127.0.0.1", port), H).serve_forever()


if __name__ == "__main__":
    if sys.argv[1:2] == ["--serve"]: serve(int(sys.argv[2]) if len(sys.argv) > 2 else 8000)
    else: print(json.dumps(default().classify(" ".join(sys.argv[1:])), indent=1))
