# Purpose: picking a method in ten seconds: from the size of the model, the card and the amount of new things to learn. The calculation from this page as a function.
from a129_4 import SIZES, need
from a130_3 import bill
def pick(size, gb, new_facts=False, customers=1, api_only=False):
    c = SIZES[size]
    if api_only: return "hosted LoRA (nobody gives you the weights)"
    if new_facts: return "none of these: facts belong in RAG"
    if customers > 20: return "LoRA per customer, one shared base"
    fits = {"everything": sum(need(c).values()) / 1e9, "LoRA": sum(bill(c, "LoRA")), "QLoRA": sum(bill(c, "QLoRA"))}
    return next((f"{k} possible ({v:.0f} GB)" + (", but try LoRA first" if k == "everything" else "") for k, v in fits.items() if v < gb * .94), f"too large: several cards or a smaller model (QLoRA needs {fits['QLoRA']:.0f} GB)")
if __name__ == "__main__":
    for a in (("8B", 24), ("8B", 141), ("32B", 24), ("32B", 80), ("70B", 48), ("70B", 80)): print(f"{a[0]:4} on {a[1]:3} GB → {pick(*a)}")
    print("8B, 50 customers →", pick("8B", 80, customers=50)); print("prices in the weights? →", pick("8B", 80, new_facts=True))
