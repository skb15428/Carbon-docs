# Purpose: from text to voice. How long does it take, and does it say what you mean? Prices, codes, dates and abbreviations are read out and written down again: as they are, and after a tidying step that writes them out in words. Plus a lock: no voice without consent.
import re, time, numpy as np
from lab import speak
from voices import text
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()
def say(n): return ONES[n] if n < 20 else TENS[n // 10] + (" " + ONES[n % 10] if n % 10 else "") if n < 100 else ONES[n // 100] + " hundred" + (" " + say(n % 100) if n % 100 else "") if n < 1000 else say(n // 1000) + " thousand" + (" " + say(n % 1000) if n % 1000 else "") if n < 100000 else say(n // 100000) + " lakh" + (" " + say(n % 100000) if n % 100000 else "")
MONTH = "January February March April May June July August September October November December".split(); single = lambda s: " ".join(ONES[int(c)] if c.isdigit() else c for c in s)
def spoken(t):          # write out what a voice would stumble over
    t = re.sub(r"(?:₹|Rs\.? ?)([\d,]+)", lambda m: say(int(m[1].replace(",", ""))) + " rupees", t); t = re.sub(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", lambda m: f"{say(int(m[1]))} {MONTH[int(m[2]) - 1]}", t); t = re.sub(r"\b([A-Z]{2})-(\d+)\b", lambda m: f"{m[1][0]} {m[1][1]} {single(m[2])}", t)
    t = re.sub(r"\border (\d{4})\b", lambda m: "order " + single(m[1]), t); t = re.sub(r"\b(\d{1,2}):(\d{2})\b", lambda m: f"{say(int(m[1]))} {say(int(m[2])) if m[2] != '00' else 'o clock'}", t); return re.sub(r"\bkm\b", "kilometres", re.sub(r"\bapprox\.", "about", t))
class Voices:          # who may be spoken with, for what, until when
    def __init__(s): s.ok, s.log = {}, []
    def consent(s, person, purpose, until): s.ok[person, purpose] = until
    def use(s, person, purpose, today, t): fine = s.ok.get((person, purpose), "") >= today; s.log.append((today, person, purpose, fine)); assert fine, f"no valid consent of {person} for “{purpose}”"; return "[This voice is made by a computer] " + t
if __name__ == "__main__":
    T = [("It costs ₹12,499.", "twelve thousand four hundred"), ("Your order 1060 arrives on 05/03/2027.", "march"), ("The MX-210 weighs approx. 4 kg.", "about"), ("Call us at 9:30.", "nine thirty"), ("Repair: Rs 1,50,000", "one lakh fifty")]
    for t, want in T: print(f"text:     {t}\n  as it is:  {text(speak(t)[0])}\n  tidied up: {text(speak(spoken(t))[0])}      ({spoken(t)})")
    from kokoro_onnx import Kokoro; import lab; k = Kokoro(f"{lab.DIR}/kokoro/model.onnx", f"{lab.DIR}/kokoro/voices.npz"); k.create("Hello.", voice="af_heart"); print("\nsentence        | calculating time | sound")
    for n, t in (("one word", "Yes."), ("one sentence", "Your parcel arrives tomorrow."), ("three sentences", "Your parcel arrives tomorrow. The courier will ring the bell twice. If nobody is at home, he will leave it with a neighbour.")): s = time.perf_counter(); a, r = k.create(t, voice="af_heart"); d = time.perf_counter() - s; print(f"{n:15} | {d:14.1f} s | {len(a) / r:.1f} s")
    v = Voices(); v.consent("Asha", "announcements", "2027-06-30"); print("\n" + v.use("Asha", "announcements", "2026-12-28", "Good morning!"))
    for who, what, day in (("Asha", "advertising", "2026-12-28"), ("Asha", "announcements", "2027-08-01")):
        try: v.use(who, what, day, "…")
        except AssertionError as e: print("refused:", e, f"({day})")
