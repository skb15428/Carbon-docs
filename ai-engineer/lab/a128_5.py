# Purpose: the same model, four exams. If the test messages are drawn from the same pot as the training, the result looks splendid. What do we see when the exam holds back people, ways of writing, or both? And how many exam questions were as good as in the training already?
import json
from tune import FORM, FORM2, NAMES, NAMES2, keep, make, score, tuned
def shingles(t, k=3): w = t.lower().split(); return {tuple(w[i:i + k]) for i in range(len(w) - k + 1)}
def near(a, B): return max(len(a & b) / len(a | b) for b in B)          # similarity with the most similar training message (Jaccard, groups of three words)
if __name__ == "__main__":
    m = keep("full-800st", lambda: tuned(steps=800)); T = make(1600, 1); S = [shingles(q) for q, _ in T]
    print("what the exam holds back        | tickets right | fields | similarity with the nearest training message")
    for n, P in (("nothing: drawn at random", make(100, 999)), ("people", make(100, 997, NAMES2, FORM)), ("ways of writing", make(100, 996, NAMES, FORM2)), ("both", make(100, 998, NAMES2, FORM2))): s = score(m, P); print(f"{n:31} | {s['all']:13.0%} | {s['field']:6.0%} | {sum(near(shingles(q), S) for q, _ in P) / 100:.2f}", flush=True)
    s = score(m, make(100, 997, NAMES2, FORM)); print("\nnew people, the names it writes:", ", ".join(f"{json.loads(a)['name']} → {json.loads(w)['name'] if w.endswith('}') else '?'}" for w, (_, a) in [*zip(s["out"], make(100, 997, NAMES2, FORM))][:6]))
