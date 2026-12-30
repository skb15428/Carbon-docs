# Purpose: a model from the notebook answers slowly, not because it's large but because Python checks and unpacks every single request. ONNX puts the same trees into a small finished program. Same answers? How much quicker, for one customer and for many? pip install skl2onnx onnxruntime
import time, numpy as np, onnxruntime as ort
from sklearn.ensemble import RandomForestClassifier
from skl2onnx import to_onnx
from churn import people
def ms(f, n=200): L = []; [L.append((lambda t: (f(), time.perf_counter() - t)[1])(time.perf_counter())) for _ in range(n)]; L.sort(); return L[n // 2] * 1000, L[int(n * .99) - 1] * 1000
if __name__ == "__main__":
    X, y = people(6000, 1); m = RandomForestClassifier(200, min_samples_leaf=10, random_state=0).fit(X, y); T = people(10_000, 2)[0].astype(np.float32); o = ort.SessionOptions(); o.intra_op_num_threads = 1
    blob = to_onnx(m, T[:1], options={"zipmap": False}).SerializeToString(); s = ort.InferenceSession(blob, o, providers=["CPUExecutionProvider"]); go = lambda x: s.run(None, {"X": x})[1][:, 1]
    a, b = m.predict_proba(T)[:, 1], go(T); print(f"largest difference between both answers: {np.abs(a - b).max():.1e}; the same decision for {((a > .5) == (b > .5)).sum():,} of 10,000\n"); print("200 trees        | notebook model | ONNX     | quicker")
    for n, k in ((1, 60), (100, 40), (10_000, 8)): (p, p99), (q, q99) = ms(lambda: m.predict_proba(T[:n]), k), ms(lambda: go(T[:n]), k); print(f"{n:6,} at once   | {p:11.2f} ms | {q:5.2f} ms | × {p / q:.0f}")
    print(f"\nfile: {len(blob) / 1e6:.1f} MB, needs neither Python nor scikit-learn: also runs in a phone, in Java, in C#")
