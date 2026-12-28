# Purpose: testing a voice agent without telephoning. A computer voice plays the customer, the call goes through noise and telephone, is written down, and the service desk from topic 73 acts. Marked by the end state in the database: how much is lost on the way from speech to text?
import numpy as np
from desk import TASKS, workflow
from lab import speak
from voices import SMALL, noise, phone, text, wer, words
DIGIT = {v: k for k, v in SMALL.items() if len(v) == 1}; import re
def spoken(t): return re.sub(r"\d", lambda m: " " + DIGIT[m[0]] + " ", t.replace("MX-", "M X ").replace("KT-", "K T "))
def back(t):          # tidy up what was heard: number words and single digits together, codes with a hyphen
    w = [SMALL.get(x.lower().strip(".,?!"), x) for x in t.split()]; t = " ".join(w); t = re.sub(r"(?<=\d)[ ,.\-]+(?=\d)", "", t); t = re.sub(r"\b(M[\s.]*X|K[\s.]*T|A[\s.]*F|W[\s.]*P|I[\s.]*C|R[\s.]*C|T[\s.]*S)[\s.\-]*(\d+)", lambda m: re.sub(r"[\s.]", "", m[1]).upper() + "-" + m[2], t, flags=re.I); return re.sub(r"\b(\d{5})(\d{5})\b", r"\1 \2", t)
PICK = [i for i in range(24) if i not in (20, 21)]; WAY = {"typed": None, "quiet room": lambda a, i: (a, 24000), "telephone": lambda a, i: phone(a), "telephone, noise 5 dB": lambda a, i: phone(noise(a, 5, i))}
if __name__ == "__main__":
    voices = ["bm_george", "af_bella", "hm_omega", "hf_alpha"]; print(f"{len(PICK)} calls, four voices (two of them Hindi voices)\n{'':24} words wrong | right end state | … with tidied-up numbers"); R = {}
    for n, way in WAY.items():
        H = [TASKS[i][0] if way is None else text(*way(speak(spoken(TASKS[i][0]), voices[i % 4])[0], i)) for i in PICK]; ok = []
        for f in (lambda t: t, back):
            k = 0
            for i, h in zip(PICK, H):
                try: a, db = workflow(f(h)); k += bool(TASKS[i][2](db, a))
                except Exception: pass
            ok.append(k)
        R[n] = H; print(f"{n:24} {wer([(spoken(TASKS[i][0]), h) for i, h in zip(PICK, H)]):11.0%} | {ok[0]:9} of {len(PICK)} | {ok[1]:9} of {len(PICK)}")
    print("\nexamples, telephone with noise:"); [print(f"  said:  {TASKS[PICK[j]][0]}\n  heard: {R['telephone, noise 5 dB'][j]}\n  tidy:  {back(R['telephone, noise 5 dB'][j])}") for j in (1, 8, 14)]
