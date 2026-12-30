# Purpose: the same photo has been uploaded forty times: smaller, darker, with a logo, mirrored. Ten hits that are all the same are one hit. How do you recognise “the same” without throwing out what's only similar?
import cv2, hashlib, numpy as np
from collections import Counter
from looks import *
def dhash(x): g = cv2.resize(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), (9, 8), interpolation=cv2.INTER_AREA).astype(int); return int("".join("01"[int(v)] for v in (g[:, 1:] > g[:, :-1]).ravel()), 2)          # 8 × 8: is it getting brighter towards the right? 64 bits
ham = lambda a, b: (a ^ b).bit_count(); Z = 96
def change(x, how, r):
    if how == "saved again (JPEG 40)": return cv2.imdecode(cv2.imencode(".jpg", x, [1, 40])[1], 1)
    if how == "half as large": return cv2.resize(cv2.resize(x, (Z // 2, Z // 2), interpolation=cv2.INTER_AREA), (Z, Z))
    if how == "darker, warmer": return np.clip(x * np.array([.85, .72, .6]), 0, 255).astype(np.uint8)
    if how == "logo in the corner": y = x.copy(); cv2.rectangle(y, (Z - 34, Z - 16), (Z - 4, Z - 4), (250, 250, 250), -1); cv2.putText(y, "abc", (Z - 31, Z - 6), 0, .4, (0, 0, 0), 1); return y
    if how == "10% cut off": k = Z // 10; return cv2.resize(x[k // 2:, k:], (Z, Z))
    if how == "mirrored": return x[:, ::-1].copy()
    if how == "turned by 8°": return cv2.warpAffine(x, cv2.getRotationMatrix2D((Z / 2, Z / 2), 8, 1.05), (Z, Z), borderMode=cv2.BORDER_REPLICATE)
    return x
if __name__ == "__main__":
    m = eye(); r = np.random.default_rng(2); O = [shot(Product(NEW + i), r, Z) for i in range(1500)]; sm = lambda X: m.look([cv2.resize(x, (S, S), interpolation=cv2.INTER_AREA) for x in X]); h, V = [dhash(x) for x in O], sm(O); other = sm([shot(Product(NEW + i), r, Z) for i in range(1500)]); oh = [dhash(shot(Product(NEW + i), r, Z)) for i in range(1500)]
    pairs_ = [(a, b) for a, b in r.integers(1500, size=(60_000, 2)) if a != b]; d = np.array([ham(h[a], h[b]) for a, b in pairs_]); c = (V[[a for a, _ in pairs_]] * V[[b for _, b in pairs_]]).sum(1); T, U = 10, float(np.quantile(c, .9999)); print(f"called “the same photo” if:                    file identical | fingerprint differs in ≤ {T} of 64 bits | vectors more alike than {U:.2f}")
    def row(n, X): e = sm(X); print(f"{n:46} | {np.mean([hashlib.md5(a.tobytes()).digest() == hashlib.md5(b.tobytes()).digest() for a, b in zip(O, X)]):13.0%} | {np.mean([ham(a, dhash(b)) <= T for a, b in zip(h, X)]):38.0%} | {np.mean((V * e).sum(1) > U):.0%}")
    [row(n, [change(x, n, r) for x in O]) for n in ("copied", "saved again (JPEG 40)", "half as large", "darker, warmer", "logo in the corner", "10% cut off", "mirrored", "turned by 8°")]
    print(f"{'WRONG: another photo of the same product':46} | {0:13.0%} | {np.mean([ham(a, b) <= T for a, b in zip(h, oh)]):38.0%} | {np.mean((V * other).sum(1) > U):.0%}\n{'WRONG: two different products':46} | {0:13.0%} | {np.mean(d <= T):38.2%} | {np.mean(c > U):.2%}")
    many = r.zipf(1.8, 1500).clip(1, 60); how = ["saved again (JPEG 40)", "half as large", "darker, warmer", "logo in the corner"]; stock = [(i, change(O[i], how[r.integers(4)], r) if k else O[i]) for i in range(1500) for k in range(many[i])]; H = [dhash(x) for _, x in stock]; W = sm([x for _, x in stock]); own = np.array([i for i, _ in stock]); print(f"\n{len(stock):,} pictures of 1,500 photos ({1 - 1500 / len(stock):.0%} are copies)"); D = 0; bad = 0
    q = r.choice(1500, 300, replace=False); best = [np.argsort(-(W @ v))[:200] for v in sm([shot(Product(NEW + int(i)), r, Z) for i in q])]; print(f"among the first ten hits are {np.mean([len(set(own[b[:10]])) for b in best]):.1f} different photos", end="")
    def thin(b):
        out = []
        for i in b:
            if all(ham(H[i], H[j]) > T for j in out): out.append(i)
            if len(out) == 10: break
        return out
    F_ = [thin(b) for b in best]; print(f"; after leaving out equal fingerprints {np.mean([len(set(own[f])) for f in F_]):.1f}")
