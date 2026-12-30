# Purpose: standards that people keep. The same rule in four forms: a page in the wiki, a template, a check in the pipeline, already built in. How many projects follow it after a year, and what does it cost?
import numpy as np
FORMS = {"a page in the wiki": (.35, .75, 2), "a template to copy": (.60, .85, 4), "a check in the pipeline (red = stop)": (.93, 1.0, 9), "already built into the road": (.99, 1.0, 16)}          # share at the beginning; what's left of it per quarter; days of work
def year(start, keep, n=40, seed=0): r = np.random.default_rng(seed); on = r.random((4000, n)) < start; return [on.mean()] + [(on := on & (r.random(on.shape) < keep)).mean() for _ in range(4)]
if __name__ == "__main__":
    print("rule: “no prompt goes live without an exam”  (40 projects)\nform                                  | at the start | after a year | projects without | days of work")
    for n, (s, k, d) in FORMS.items(): y = year(s, k); print(f"{n:37} | {y[0]:12.0%} | {y[-1]:12.0%} | {40 * (1 - y[-1]):16.0f} | {d}")
    print("\none incident (topic 148) costs about 20 days. So the check pays for itself with the first one it prevents"); print("but not everything belongs in a check: three hard rules, the rest are recommendations with a reason")
