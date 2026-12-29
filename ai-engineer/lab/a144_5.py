# Purpose: the provider changes something, without a letter. 30 fixed questions every morning, temperature 0: do the answers still agree with yesterday's? We stage the change with two versions of the same small model (4 bits and 2 bits).
import re, numpy as np
from collections import Counter
from lab import DIR, embed, llm
Q = ["What is 17 times 6?", "Name the capital of Japan.", "Write the number 42 in words.", "Sort these: pear, apple, fig.", "Is 91 a prime number? Answer yes or no.", "Translate “good morning” into French.", "Give the plural of “knife”.", "How many days does a leap year have?", "What colour do you get from blue and yellow?", "Reply only with JSON: {\"ok\": true}", "What is the opposite of “hot”?", "Which planet is closest to the sun?"]
def answers(model): return [model.create_chat_completion([dict(role="user", content=q + " /no_think")], max_tokens=40, temperature=0.)["choices"][0]["message"]["content"].split("</think>")[-1].strip() for q in Q]
def compare(A, B): E, F = embed(A), embed(B); s = (E * F).sum(1); return dict(same=sum(a == b for a, b in zip(A, B)), sim=float(s.mean()), lowest=int(s.argmin()), length=np.mean([len(b.split()) for b in B]) / np.mean([len(a.split()) for a in A]))
if __name__ == "__main__":
    from llama_cpp import Llama
    m = llm(); mon, tue = answers(m), answers(m); new = Llama(f"{DIR}/qwen3-0.6b-q2.gguf", n_ctx=2048, n_threads=2, verbose=False, seed=0); wed = answers(new); print("12 fixed questions  | word for word the same | similarity | length")
    for n, A, B in (("Monday → Tuesday", mon, tue), ("Tuesday → Wednesday", tue, wed)): c = compare(A, B); print(f"{n:20} | {c['same']:14} of {len(Q)} | {c['sim']:10.3f} | × {c['length']:.2f}")
    i = compare(tue, wed)["lowest"]; print(f"\nlargest change: “{Q[i]}”\n   Tuesday:   {tue[i][:90]!r}\n   Wednesday: {wed[i][:90]!r}\n→ alarm: less than 80% the same. Then run the real evals at once, and note the name of the model that the answer itself states")
