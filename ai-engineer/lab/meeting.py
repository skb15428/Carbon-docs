# meeting.py: invented team meetings of Kaveri Home with everything that makes notes difficult: decisions that are changed half an hour later, promises (“I'll do that”), questions nobody accepts, small talk. With the right solution, so that one can measure. Used by case study A13.
import numpy as np
WHO = ["Asha", "Ravi", "Meera", "Imran"]; VOICE = dict(Asha="af_heart", Ravi="am_michael", Meera="bf_emma", Imran="bm_george")
TOPIC = {"the new supplier for lamps": ("Lotus Lights", "Sunrise Glass", "Bright and Sons"), "the start of the app": ("the ninth of March", "the second of April", "the fifteenth of May"), "the budget for Diwali ads": ("four lakh rupees", "six lakh rupees", "nine lakh rupees"), "the opening day in Nashik": ("Monday the third", "Friday the seventh", "Saturday the fifteenth"), "the return period": ("30 days", "45 days", "60 days"), "the colour of the new packaging": ("dark green", "orange", "plain brown"), "the place of the summer party": ("the garden", "the roof terrace", "the river house"), "the number of new people at the desk": ("two people", "three people", "five people")}
TASK = [("send the contract to the supplier", "Friday"), ("ask the printer for a price", "Wednesday"), ("write to the landlord in Nashik", "Monday"), ("test the payment in the app", "Thursday"), ("prepare the numbers for October", "Tuesday"), ("book the room for the training", "Friday"), ("call the courier about the late parcels", "tomorrow"), ("draft the new return rules", "next week")]
SMALL = ["Can everybody hear me?", "Sorry, I was on mute.", "The coffee machine is broken again.", "I think we had that last week already.", "That sounds sensible.", "One moment, my screen has frozen.", "What did the customers say about it?", "The numbers were better in September.", "I am not sure about that.", "Let us come back to that later."]
def meeting(seed=0, changed=4):          # [(speaker, text, mark)], {topic: decision that counts}, [(owner, task, day)]
    r = np.random.default_rng(seed); T, final, todo = [], {}, []; say = lambda w, t, m="": T.append((w, t, m)); any_ = lambda no=(): str(r.choice([w for w in WHO if w not in no])); chat = lambda n: [say(any_(), str(r.choice(SMALL))) for _ in range(n)]
    topics = list(r.permutation(list(TOPIC))); tasks = [TASK[i] for i in r.permutation(len(TASK))]; later = []; chat(3)
    for i, t in enumerate(topics):
        a, b, c = [TOPIC[t][j] for j in r.permutation(3)]; w = any_(); say("Asha", f"Next point: {t}."); say(w, f"I would suggest {a}."); say(any_((w,)), f"Or {b}, that would be possible too."); chat(int(r.integers(1, 4))); say("Asha", f"All right, we take {a} for {t}.", "decision"); final[t] = a
        if i < changed: later.append((t, c))
        o = any_(("Asha",)); k, d = tasks[i]
        if i % 3 == 0: say(o, [f"I'll {k} by {d}.", f"Leave that to me, I am going to {k} by {d}.", f"Put me down for it: {k}, by {d}."][(i // 3 + seed) % 3], "promise"); todo.append((o, k, d))
        elif i % 3 == 1: say("Asha", [f"{o}, can you {k} by {d}?", f"{o}, would you {k}? We need it by {d}."][(i // 3 + seed) % 2], "request"); say(o, ["Yes, I'll do that.", "Fine, no problem.", "Of course."][(i // 3 + seed) % 3], "yes"); todo.append((o, k, d))
        else: say(any_(), f"Somebody should {k} at some point.", "nobody"); chat(1)
        if i >= 5 and later: t2, c2 = later.pop(0); say(any_(("Asha",)), f"About {t2} again: that won't work, I have just checked."); say("Asha", f"Then we change that: {c2} for {t2}.", "change"); final[t2] = c2
    for t2, c2 in later: say("Asha", f"One more thing on {t2}: we now go with {c2}.", "change"); final[t2] = c2
    chat(2); say("Asha", "Thank you, everybody, see you next week."); return T, final, todo
def text(T): return "\n".join(f"{w}: {t}" for w, t, _ in T)
if __name__ == "__main__": T, F, D = meeting(); print(text(T)[:900], "\n…", len(T), "turns\n", F, "\n", D)
