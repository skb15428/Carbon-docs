# Purpose: does the search understand Hindi and Hinglish? Eight questions in three forms against eight English passages, with two English models and a multilingual one. And: what do the small words in front ("query:", "passage:") do?
import numpy as np
from lab import embed, _run
QS = [("How long can I return a parcel?", "पार्सल कितने दिनों में वापस कर सकते हैं?", "parcel kitne din mein return kar sakte hain?"), ("Where is my order?", "मेरा ऑर्डर कहाँ है?", "mera order kahan hai?"), ("The screen is broken", "स्क्रीन टूट गई है", "screen toot gayi hai"),
      ("I forgot my password", "मैं अपना पासवर्ड भूल गया", "main apna password bhool gaya"), ("I want my money back", "मुझे मेरे पैसे वापस चाहिए", "mujhe mere paise wapas chahiye"), ("The courier was rude", "कूरियर वाले ने बदतमीज़ी की", "courier wale ne badtameezi ki"),
      ("Change my address", "मेरा पता बदलें", "mera pata badal do"), ("Cancel my subscription", "मेरी सदस्यता रद्द करें", "meri subscription band karo")]
DOCS = ["Goods may be sent back within 30 days of delivery.", "Track an order with its number on the status page.", "Damaged displays are replaced under warranty.", "Reset your login on the sign-in page with a code.", "Refunds arrive on your card within five days.",
        "Complaints about drivers go to the service desk.", "You can edit the delivery location until dispatch.", "Memberships can be ended at any time in the settings."]
print("right passage first (of 8)   English  Hindi  Hinglish")
for name, m in (("MiniLM (English)", "minilm"), ("bge-small (English)", "bge"), ("e5-small (100 languages)", "e5")): D = embed(DOCS, m); print(f"{name:28}", "  ".join(f"{int((embed([q[k] for q in QS], m, 'query') @ D.T).argmax(1).__eq__(np.arange(8)).sum()):6}" for k in range(3)))
def raw(texts, m="e5"): v = np.concatenate([(h * a[..., None]).sum(1) / a.sum(1)[:, None] for h, a in _run(m, texts, 16)]); return v / np.linalg.norm(v, axis=1, keepdims=True)                      # without any words in front
every = [t for q in QS for t in q]; want = np.repeat(np.arange(8), 3)
for name, qp, dp in (("query: / passage:", "query: ", "passage: "), ("nothing in front", "", ""), ("swapped", "passage: ", "query: ")): s = raw([qp + q for q in every]) @ raw([dp + d for d in DOCS]).T; print(f"e5, {name:20} {(s.argmax(1) == want).sum():2} of 24 right | similarity: right passage {s[np.arange(24), want].mean():.3f}, others {np.delete(s, 0, 1).mean():.3f}")
