# Purpose: step 4: “explain it to a product manager”. A checker for what makes an answer hard for a non-engineer: jargon, long sentences, and no word about what it means for users, time, money or risk. Run on this book's 230 kit answers, then on plain rewrites of two of them.
import re, statistics as st
from bookdata import load, words
JARGON = r"\b(tokens?|logits?|embeddings?|vectors?|tensors?|KV|cache|attention|transformer|decoder|encoder|quantiz\w*|LoRA|FP8|BF16|GPU|HBM|prefill|decode|batch\w*|latency|throughput|p95|p99|recall|precision|AUC|MRR|BM25|rerank\w*|RAG|chunk\w*|fine-tun\w*|gradient|softmax|weights?|parameters?|inference|eval\w*|schema|vLLM|grammar|adapter|shard\w*|replica\w*|SLO|top-k|k)\b"
IMPACT = r"\b(users?|customers?|people|minutes?|hours?|days?|money|₹|\$|cost\w*|cheaper|risk\w*|wait\w*|faster|slower|safe\w*|mistakes?|wrong)\b"
def check(t):
    t = re.sub(r"<[^>]+>", "", t); S = [s for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()]; w = words(t)
    return {"jargon per 100 words": 100 * len(re.findall(JARGON, t, re.I)) / w, "words per sentence": w / len(S), "impact words": len(re.findall(IMPACT, t, re.I))}
K = [t for t in load() if t["page"] and t["page"]["kit"]]; R = [check(t["page"]["kit"]["say"]) for t in K]
print(f"{len(K)} kit answers, written for engineers: median " + ", ".join(f"{k} {st.median(r[k] for r in R):.1f}" for k in R[0]))
PM = {"36 The KV cache": "When the model writes a reply, it keeps notes on everything said so far, and those notes take memory on the chip. Long chats take a lot: one very long chat can use what 35 short ones would. So how many people we can serve at once is set by memory: long chats mean fewer users per chip and a higher cost per user. We can fit more by keeping shorter notes and sharing the parts every chat has in common.",
      "129 LoRA": "Instead of retraining the whole model, which is slow and expensive, we train a small add-on, about 2% of its size. It learns our task, the original model stays as it was, and the add-on is a small file we can switch on per customer. Training took 39 minutes on a small 2-core machine, not days on special hardware. The risk is the add-on only knows what we taught it, so we test it on real messages first."}
P = {f"{t['n']} {t['t']}": t for t in K}; SHORT = {"36 The KV cache": "KV cache", "129 LoRA": "LoRA"}
print(f"\n{'':33}{'jargon/100 w':>14}{'words/sentence':>16}{'impact words':>14}")
for name, plain in PM.items():
    for label, text in (("engineer", P[name]["page"]["kit"]["say"]), ("product manager", plain)):
        r = check(text); print(f"{SHORT[name] + ', for an ' + label if label == 'engineer' else SHORT[name] + ', for a ' + label:33}{r['jargon per 100 words']:14.1f}{r['words per sentence']:16.1f}{r['impact words']:14}")
print("\nthe product-manager version: no jargon or one word explained, short sentences, and what it means for people, time, money or risk; numbers kept, units everyday")
