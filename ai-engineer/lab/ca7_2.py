# Purpose: somebody's quiet for 200 ms. Finished, or only breathing in? The trick: start thinking at once, but don't say anything yet. If he goes on, throw it away. How many ms does that win, how many answers are thought for nothing? Simulated with typical pauses.
import numpy as np
R = np.random.default_rng(1); N = 50_000
PAUSES = R.random(N) < .45          # in 45% of the turns there's a pause for thought before the real end
P = np.where(PAUSES, 1000 * np.exp(R.normal(-.75, .45, N)), 0)          # how long it is, in ms
def run(start, speak, think=440):          # start: silence before thinking begins; speak: silence before it may be heard
    cut = PAUSES & (P > speak); vain = PAUSES & (P > start) & (P <= speak); wait = np.maximum(speak, start + think); return wait, cut.mean(), (vain | cut).mean()
if __name__ == "__main__":
    print("rule                                              | silence before the answer | cut off | thought for nothing")
    for n, a in {"wait 500 ms, then think": (500, 500), "wait 900 ms, then think": (900, 900), "think after 200, speak after 640": (200, 640), "think after 200, speak after 900": (200, 900), "think at once, speak after 700": (60, 700)}.items(): w, c, v = run(*a); print(f"{n:49} | {w:22,.0f} ms | {c:7.0%} | {v:.0%}")
    print("\nwith an ear for the text: “my number is …” isn't a finished sentence → allow 1,800 ms; “yes, please.” is → 300 ms"); done = R.random(N) < np.where(PAUSES, .12, .90); lim = np.where(done, 300, 1800); cut = PAUSES & (P > lim); w = np.maximum(np.where(PAUSES & ~cut, np.where(R.random(N) < .9, 300, 1800), lim), 200 + 440); print(f"{'think after 200, limit by the text':49} | {np.median(w):16,.0f} (ø {w.mean():,.0f}) ms | {cut.mean():7.0%} | {(PAUSES & (P > 200)).mean():.0%}")
