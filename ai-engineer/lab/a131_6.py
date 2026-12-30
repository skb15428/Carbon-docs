# Purpose: getting the model to the server without damage. Melt the addition in, save it as safetensors and as ONNX, load it again somewhere else, and compare answer by answer. The usual mistakes: another format for the question, another rounding, the end sign lost.
import logging, os, time, warnings, numpy as np, torch; warnings.filterwarnings("ignore"); os.environ["TQDM_DISABLE"] = "1"
from lab import DIR
from tune import ASK, CTX, END, TEST, dec, enc, keep
from hfmodel import from_hf, to_hf, tokenizer
OUT = f"{DIR}/tickets-merged"
def same(A, B): return f"{sum(a == b for a, b in zip(A, B))} of {len(A)} answers the same"
def onnx_write(path, prompts, n=76):          # a second program that knows nothing about PyTorch
    import onnxruntime as ort; s = ort.InferenceSession(path, providers=["CPUExecutionProvider"]); out = []
    for p in prompts:
        ids = enc(p); k = len(ids)
        for _ in range(n):
            if len(ids) >= CTX: break
            t = int(s.run(None, {"ids": np.array([ids + [END] * (CTX - len(ids))], dtype=np.int64)})[0][0, len(ids) - 1].argmax())          # always the full length, the rest is filling
            if t == END: break
            ids.append(t)
        out.append(dec(ids[k:]))
    return out
if __name__ == "__main__":
    m = keep("lora-lr0.01", None); P = [ASK(q) for q, _ in TEST[:40]]; ref = m.write(P); h = to_hf(m); h.save_pretrained(OUT); tokenizer().save_pretrained(OUT); print("saved:", {f: f"{os.path.getsize(f'{OUT}/{f}') / 1e6:.2f} MB" for f in sorted(os.listdir(OUT)) if f.endswith(("safetensors", "json")) and os.path.getsize(f"{OUT}/{f}") > 2e4})
    from transformers import AutoModelForCausalLM; print("loaded again from safetensors:  ", same(ref, from_hf(AutoModelForCausalLM.from_pretrained(OUT)).write(P)))
    f = f"{OUT}/model.onnx"; torch.onnx.export(m, (torch.randint(0, 2000, (1, CTX)),), f, input_names=["ids"], dynamo=False); t = time.time(); O = onnx_write(f, P); print(f"in another program (ONNX):       {same(ref, O)}, {(time.time() - t) / 40:.2f} s each")
    print("the question without the last space:", same(ref, m.write([p[:-1] for p in P]))); print("end sign not known to the server: ", repr(dec(m.write([P[0]], 90, ids=True)[0] + [END] * 3)[-30:]), "→ without a stop it goes on to the limit")
