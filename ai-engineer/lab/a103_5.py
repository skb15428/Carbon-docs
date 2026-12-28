# Purpose: the exercise: a memory planner that reads the building plan of a model (config.json, as it lies beside every open model) and answers: how large are the weights, what does a token cost in the KV cache, how many cards, how many people? With experts (MoE) as well.
import math
BYTES = {"fp16": 2, "fp8": 1, "int4": .56}          # int4: 4 bits plus scales and a few layers that stay finer
def parameters(c):
    d, L, H = c["hidden_size"], c["num_hidden_layers"], c["num_attention_heads"]; kv, h = c.get("num_key_value_heads", H), c.get("head_dim", d // H); ff = 3 * d * c["intermediate_size"]; E = c.get("num_local_experts", 0)
    if E: ff = 3 * d * c.get("moe_intermediate_size", c["intermediate_size"]) * E + d * E          # every expert plus the signpost
    return L * (2 * d * H * h + 2 * d * kv * h + ff) + d * c["vocab_size"] * (1 if c.get("tie_word_embeddings") else 2)
def kv_mb(c, bytes_=2): H = c["num_attention_heads"]; return 2 * c["num_hidden_layers"] * c.get("num_key_value_heads", H) * c.get("head_dim", c["hidden_size"] // H) * bytes_ / 1e6
def plan(c, people, tokens, card=80, kind="fp8", use=.9, work=2., cards=(1, 2, 4, 8)):
    w, k = parameters(c) * BYTES[kind] / 1e9, kv_mb(c) * tokens / 1000
    for n in cards:
        free = card * n * use - work * n - w
        if free >= people * k: return dict(cards=n, weights=round(w, 1), per_person=round(k, 2), people=int(free / k))
    return dict(cards=None, weights=round(w, 1), per_person=round(k, 2), missing=round(people * k + w - (card * use - work) * cards[-1], 1))
L70 = dict(hidden_size=8192, num_hidden_layers=80, num_attention_heads=64, num_key_value_heads=8, intermediate_size=28672, vocab_size=128256); Q06 = dict(hidden_size=1024, num_hidden_layers=28, num_attention_heads=16, num_key_value_heads=8, head_dim=128, intermediate_size=3072, vocab_size=151936, tie_word_embeddings=True); MIX = dict(hidden_size=4096, num_hidden_layers=32, num_attention_heads=32, num_key_value_heads=8, intermediate_size=14336, vocab_size=32000, num_local_experts=8)
if __name__ == "__main__":
    assert round(parameters(L70) / 1e9, 1) == 70.6 and round(parameters(Q06) / 1e6) == 596 and 46 < parameters(MIX) / 1e9 < 47; assert abs(kv_mb(L70) - .328) < .001
    for n, c, p in (("Llama 3.1 70B, 50 people", L70, (50, 4000)), ("the same, 300 people", L70, (300, 4000)), ("the same, 300 × 32,000 tokens", L70, (300, 32000)), ("Mixtral 8×7B, 100 people", MIX, (100, 4000)), ("the tiny one, 100 people", Q06, (100, 4000))): r = plan(c, *p); print(f"{n:30} → {r}")
    a, b = plan(L70, 50, 4000), plan(L70, 50, 4000, kind="int4"); assert a["cards"] == 2 and b["weights"] < a["weights"]; assert plan(L70, 300, 32000)["cards"] is None; print("all checks passed")
