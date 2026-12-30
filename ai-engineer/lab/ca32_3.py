# Purpose: labelling a clip by hand costs ₹900. A program that doesn't have to be quick may do what the car can't: look into the future of the clip. How exactly does it know where the other car was, and which clips does a person have to look at all the same?
import numpy as np
def clip(r, n=100, dt=.1):          # another car, 10 seconds: distance and side; it brakes or changes lane; the camera sees it with noise, sometimes not at all
    a = np.zeros((n, 2)); t0 = r.integers(20, 70); a[t0:t0 + r.integers(8, 25), 0] = -r.uniform(0, 3.5); s = r.integers(10, 70); w = r.uniform(-1.6, 1.6); a[s:s + 8, 1] += w; a[s + 8:s + 16, 1] -= w; v = np.cumsum(a, 0) * dt + [r.uniform(-1, 3), 0]; x = np.cumsum(v, 0) * dt + [r.uniform(30, 65), r.uniform(-4, 4)]; z = x + r.normal(size=(n, 2)) * np.c_[.02 * x[:, 0] + .15, .006 * x[:, 0] + .08]; gone = np.zeros(n, bool)
    if r.random() < .6: g = r.integers(10, 80); gone[g:g + r.integers(4, 18)] = True          # hidden behind a lorry
    z[r.random(n) < .03] += r.normal(0, 4, 2)          # a slip of the recogniser
    return x, v, z, gone
def track(z, gone, future, dt=.1, q=2.5):          # constant speed + corrections (Kalman); `future`: afterwards once more from the back to the front
    F = np.array([[1, dt], [0, 1]]); Q = q ** 2 * np.array([[dt ** 4 / 4, dt ** 3 / 2], [dt ** 3 / 2, dt ** 2]]); out = np.zeros((len(z), 2, 2)); bad = 0; sure = np.zeros(len(z))
    for k in (0, 1):
        m, P = np.array([np.median(z[:5, k]), 0.]), np.diag([1., 25.])          # start: the middle of the first five, in case the very first one's a slip
        M, C, Mp, Cp = [], [], [], []
        for i in range(len(z)):
            mp, Pp = F @ m, F @ P @ F.T + Q; Mp.append(mp); Cp.append(Pp); R = ((.02 * max(z[i, 0], 3) + .15) if k == 0 else (.006 * max(z[i, 0], 3) + .08)) ** 2; e = z[i, k] - mp[0]; ok = not gone[i] and e * e < 16 * (Pp[0, 0] + R); bad += (not gone[i]) and not ok; K = Pp[:, 0] / (Pp[0, 0] + R) * ok; m, P = mp + K * e, Pp - np.outer(K, Pp[0]); M.append(m); C.append(P)
        if future:
            for i in range(len(z) - 2, -1, -1): G = C[i] @ F.T @ np.linalg.inv(Cp[i + 1]); M[i] = M[i] + G @ (M[i + 1] - Mp[i + 1]); C[i] = C[i] + G @ (C[i + 1] - Cp[i + 1]) @ G.T
        out[:, k] = M; sure += [c[0, 0] for c in C]
    return out, bad, np.sqrt(sure)          # sure: by how much it thinks it may be wrong
if __name__ == "__main__":
    r = np.random.default_rng(0); T = [clip(r) for _ in range(600)]; E = {k: [] for k in ("as seen, picture by picture", "in the car (only the past)", "afterwards (past and future)")}; H = {k: [] for k in E}; W = {k: [] for k in E}
    for x, v, z, g in T:
        A, B = track(z, g, False)[0], track(z, g, True)[0]; raw = z.copy(); last = 0
        for i in range(len(z)): raw[i] = raw[last] if g[i] else raw[i]; last = last if g[i] else i
        for k, p, u in (("as seen, picture by picture", raw, np.gradient(raw, .1, axis=0)), ("in the car (only the past)", A[:, :, 0], A[:, :, 1]), ("afterwards (past and future)", B[:, :, 0], B[:, :, 1])): d = np.hypot(*(p - x).T); E[k].append(np.median(d)); H[k].append(d[g].mean() if g.any() else np.nan); W[k].append(np.median(np.abs(u - v)[:, 0]))
    print("600 clips of 10 s: how far off is the position? | middle | while it's hidden | speed off by"); [print(f"{k:48}| {np.mean(E[k]) * 100:3.0f} cm | {np.nanmean(H[k]) * 100:14.0f} cm | {np.mean(W[k]):.2f} m/s") for k in E]
    S = []
    for x, v, z, g in T: B, bad, sure = track(z, g, True); h = (np.abs(z[:, 0] - B[:, 0, 0]) / (.02 * z[:, 0].clip(3) + .15))[~g]; m = np.convolve(((z[:, 0] - B[:, 0, 0]) / (.02 * z[:, 0].clip(3) + .15))[~g], np.ones(8) / 8, "valid"); S.append((np.hypot(*(B[:, :, 0] - x).T).max(), sure.max() * (1 + np.abs(m).max()), 0))          # it's unsure itself, or eight pictures in a row all lie on the same side
    err, sus, _ = np.array(S).T; o = np.argsort(-sus); wrong = err > np.quantile(err, .9); print("\nthe worst tenth of the labels (off by more than " + f"{np.quantile(err, .9) * 100:.0f} cm somewhere). a person looks at …"); [print(f"   {f:4.0%} of the clips, {n:26}: {wrong[i].sum() / wrong.sum():4.0%} of the bad ones found, per clip ₹{4 + f * 900:.0f}") for f in (.05, .1, .2) for n, i in (("the most suspicious", o[:int(f * 600)]), ("by lot", r.choice(600, int(f * 600), replace=False)))]
