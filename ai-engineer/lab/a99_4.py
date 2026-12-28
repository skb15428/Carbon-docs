# Purpose: accents, noise, telephone, mixed languages. The same sentences with other voices, with noise, over the telephone; and three sentences half Hindi, half English. How many words are wrong, and what helps: naming the language, a list of the names that occur?
import re, numpy as np
from lab import hear, speak
from voices import LINES, noise, phone, text, wer
L = LINES[:12]; say = {v: [speak(t, v)[0] for t in L] for v in ("af_heart", "bm_george", "hf_alpha", "hm_omega", "jf_alpha")}; score = lambda A, **kw: wer([(t, text(a, **kw)) for t, a in zip(L, A)])
print("voice (each speaks the same 12 English sentences)       words wrong"); [print(f"  {n:52} {score(say[v]):.0%}") for v, n in (("af_heart", "American"), ("bm_george", "British"), ("hf_alpha", "Hindi voice, woman"), ("hm_omega", "Hindi voice, man"), ("jf_alpha", "Japanese voice"))]
print("\nnoise: voice louder by …"); [print(f"  {db:3} dB {'(café)' if db == 10 else '(as loud as the voice)' if db == 0 else '':24} {score([noise(a, db) for a in say['af_heart']]):.0%}") for db in (20, 10, 5, 0)]
P = [phone(a) for a in say["af_heart"]]; print(f"  telephone (8,000 values a second)  {wer([(t, text(a, r)) for t, (a, r) in zip(L, P)]):.0%}\n  telephone and noise at 10 dB       {wer([(t, text(noise(a, 10), r)) for t, (a, r) in zip(L, P)]):.0%}")
M = [("मेरा order अभी तक नहीं आया।", "My order hasn't come yet."), ("Please मेरा refund जल्दी कर दीजिए।", "Please make my refund quickly."), ("यह mixer खराब है, मुझे exchange चाहिए।", "This mixer is broken, I want an exchange.")]
print("\nHindi and English mixed")
from kokoro_onnx import Kokoro; import lab; k = Kokoro(f"{lab.DIR}/kokoro/model.onnx", f"{lab.DIR}/kokoro/voices.npz")
for t, en in M: p = re.sub(r"\((en|hi)[a-z-]*\)", "", k.tokenizer.phonemize(t, "hi")); a, r = k.create(p, voice="hf_alpha", lang="hi", is_phonemes=True); a = np.asarray(a, np.float32); print(f"  said: {t}\n    language “en”: {text(a, r, lang='en')}\n    language “hi”: {text(a, r, lang='hi')}\n    left open:     {text(a, r, lang=None)}")
a = speak("The MX-410 and the Kaveri Plus membership", "bm_george")[0]; print(f"\nnames: without help: {text(a)}\n       with a list:  {text(a, prompt='Kaveri Home, MX-210, MX-410, Kaveri Plus')}")
