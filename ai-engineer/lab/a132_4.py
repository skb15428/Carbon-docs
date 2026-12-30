# Purpose: GRPO: no model answers, only points. For each message the model tries eight times; whatever gets more points than the group's average is strengthened. Do tickets get better if somebody only says “4 of 6 right”?
import copy, json
from prefer import NEW, POOL, TEST, grpo, make, right, score, start
KEYS = ["name", "city", "item", "order", "kind", "wish"]; GOLD = dict(POOL)
def points(q, t): return right(t, GOLD[q])          # how many of the fields are right? This is all the model gets to know
def fields(m, T=TEST): s = score(m, T); return dict(all=s["all"], json=s["json"], **{k: sum(f'"{k}": {json.dumps(json.loads(a)[k])}' in w for w, (_, a) in zip(s["out"], T)) / len(T) for k in KEYS})
def line(d): return f"{d['all']:7.0%} | {d['json']:4.0%} | " + " | ".join(f"{d[k]:5.0%}" for k in KEYS)
def trained(name, reward, steps, lr, **kw): from prefer import keep; seen = []; return keep(name, lambda: grpo(copy.deepcopy(start()), POOL, reward, steps, lr, watch=lambda i, r, S, b: seen.append((i, r)) or print(f"   step {i:3}: {r:.3f} points on average", flush=True), **kw))
if __name__ == "__main__":
    print("points while training (8 attempts at 8 messages per step):"); m = trained("grpo-right", points, 160, 2e-5); print(f"\n{'':22} | tickets | JSON | " + " | ".join(f"{k:5}" for k in KEYS)); print(f"{'after the fine-tune':22} | {line(fields(start()))}\n{'after GRPO':22} | {line(fields(m))}"); print(f"{'new ways of writing':22} | {line(fields(start(), NEW))}\n{'   after GRPO':22} | {line(fields(m, NEW))}")
