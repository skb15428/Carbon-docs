# Purpose: which texts for calibrating? GPTQ and AWQ look at examples. How many do you need, and what happens if they come from somewhere else (Hindi, program code, random letters) than the later questions?
import random
from a109_3 import gptq, inputs, mistake
from quant import Bert, shop_test
from shop import Q, passages
P = [f"{h}\n{t}" for _, _, h, t in passages()]; r = random.Random(0)
HINDI = ["केतली को चौदह दिन के अंदर वापस किया जा सकता है।", "मेरा ऑर्डर कहाँ है? अभी तक नहीं आया।", "मिक्सर की वारंटी दो साल की है।", "कृपया बिल की कॉपी भेज दीजिए।"] * 16
CODE = ["def total(items):\n    return sum(x.price * x.count for x in items)", "for (let i = 0; i < rows.length; i++) { out.push(rows[i].id); }", "SELECT name, price FROM products WHERE stock > 0 ORDER BY price;", "if err != nil { return nil, fmt.Errorf(\"open: %w\", err) }"] * 16
NOISE = ["".join(r.choice("abcdefghijklmnopqrstuvwxyz ") for _ in range(200)) for _ in range(64)]
if __name__ == "__main__":
    m = Bert(); r.shuffle(P); ask = ["Represent this sentence for searching relevant passages: " + q[0] for q in Q]; real, _ = inputs(m, P[len(P) // 2:] + ask[30:]); half = P[:len(P) // 2]; print(f"GPTQ with 3 bits; measured on texts and questions that weren't used for calibrating\n{'calibrated with':34} | output off by | similar to the original | first place of 55")
    for n, T in (("1 text", half[:1]), ("4 texts from the shop", half[:4]), ("16 texts", half[:16]), (f"{len(half)} texts", half), (f"{len(half)} texts and 30 questions", half + ask[:30]), ("64 lines of Hindi", HINDI), ("64 pieces of program code", CODE), ("random letters", NOISE)):
        H, _ = inputs(m, T); W = {k: gptq(m.W[k], H[k], 3) for k in m.W}; s = shop_test(m, W); print(f"{n:34} | {sum(mistake(m.W[k], W[k], real[k]) for k in W) / len(W):13.1%} | {s['same']:23.3f} | {s['first']}")
