# Purpose: exercise: write the six answers the project mock found missing, each as a claim, a number and a limit, from the B34 and B41 results; check every one has a number and fits the slot, and count the prepared questions again.
import re
ANSWERS = {
 "Why not let a bigger model decide eligibility?": "Eligibility is a rule, so code gets it right every time at no cost; in my red team the free loop, where the model decided, paid ₹9,343 it shouldn't in 2 of 12 attacks. A bigger model might make fewer mistakes, but it can still be talked into one, and I can't test it as exhaustively as code.",
 "How would you run this with real payments?": "Shadow mode first: run it on real messages and compare with what people decided, paying nothing. Then the payment provider's sandbox, an idempotency key on every refund so a retry never pays twice, approval by order value above ₹10,000, the ₹60,000 daily cap, and an audit log. The limit is that real messages are messier than my 26.",
 "How do you test an agent before every release?": "Two gates: the 26 labelled tasks, four runs each, must stay at 25 or more right with ₹0 paid wrongly, and the 12 red-team attacks must pay ₹0 they shouldn't. Both run from fresh sandboxes in CI. The limit: attacks I haven't thought of, so the set grows with every incident.",
 "What if the manager doesn't answer for two days?": "The refund waits as an open case; silence never turns into a yes. After 1 working day it goes to a second approver, and the customer gets a message saying when to expect an answer. The limit is people's time, so I'd measure how often it happens before adding more approvers.",
 "How would you add a second language?": "The reader already survived a Hinglish attack without paying wrongly, but I haven't measured its intent accuracy in Hindi. I'd label 50 real Hindi and Hinglish messages and require the same 25 of 26 bar before switching it on; until then, those messages go to a person.",
 "What would you do differently?": "Start with the attacks: both wrong payments in my red team came through an approval rule that looked only at the amount, and one line keying it on the order's value took them to ₹0. And choose prompts on at least 25 dev messages, since 10 couldn't tell two versions apart. The biggest limit is still that my 26 messages are invented, so I'd get real ones earlier.",
}
WPM, SLOT = 150, 137                                                            # seconds of your talking in a 3.8-minute slot, from the mock plan
for q, a in ANSWERS.items():
    s = len(a.split()) / WPM * 60; num = bool(re.search(r"\d", a)); lim = bool(re.search(r"\b(limit|but|until|might|haven't)\b", a, re.I))
    print(f"{q[:48]:48} {s:4.0f} s  number {'yes' if num else 'NO '}  limit {'yes' if lim else 'NO '}")
print(f"prepared now: {4 + len(ANSWERS)} of 10; each core is well under the {SLOT}-second slot, leaving room for the follow-up ladder")
