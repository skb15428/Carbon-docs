# Purpose: what's been read once needn't be read again. Really measured with the tiny model: the same long beginning (rules of a shop) and three different questions. First token with an empty memory, then with the notes kept, then with one changed word right at the front.
import time
import lab
RULES = "You are the assistant of a kitchen shop. " + " ".join(f"Rule {i}: goods of group {i} can be returned within {10 + i} days if they're unused and in the original box." for i in range(1, 41)); Q = ["Can I return a kettle of group 7?", "What about group 12?", "I've lost the box, what now?"]
def first_token(llm, ids, keep):          # keep: how many tokens at the front are already in the notes and stay
    llm.n_tokens = keep; llm._ctx.kv_cache_seq_rm(0, keep, -1); t = time.perf_counter(); llm.eval(ids[keep:]); llm.sample(temp=0.); return time.perf_counter() - t
def common(a, b): return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
if __name__ == "__main__":
    llm = lab.llm(); tok = lambda s: llm.tokenize(s.encode()); first_token(llm, tok("warm up"), 0); old = []; print("question                              | tokens | already known | first token")
    for name, text in [(q, RULES + "\n\nQuestion: " + q) for q in Q] + [("the same, but “Hello!” at the front", "Hello! " + RULES + "\n\nQuestion: " + Q[2])]: ids = tok(text); k = min(common(old, ids), len(ids) - 1); s = first_token(llm, ids, k); print(f"{name:37} | {len(ids):6} | {k:13} | {s * 1000:6.0f} ms"); old = ids
