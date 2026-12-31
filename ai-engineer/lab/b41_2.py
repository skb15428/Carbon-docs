# Purpose: step 2: being wrong and changing your mind, with numbers. The B34 story: two prompts both scored 10 of 10 on a 10-message dev set, then 23 and 26 of 26 on the eval. How likely a worse prompt is to look perfect on a small set, how many messages would have caught it, and how much data it takes to tell two good options apart.
import math
def p_perfect(acc, n): return acc ** n                                         # chance that a prompt with this accuracy makes no mistake on n messages
def n_to_catch(acc, sure=0.95): return math.ceil(math.log(1 - sure) / math.log(acc))   # messages needed to see at least one mistake with this certainty
def n_per_option(p1, p2, z_a=1.96, z_b=0.84):                                  # messages per option to tell p1 from p2 (5% false alarm, 80% power)
    pb = (p1 + p2) / 2; return math.ceil((z_a * math.sqrt(2 * pb * (1 - pb)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p1 - p2) ** 2)
a = 23 / 26
print(f"the weaker prompt is {a:.1%} right (23 of 26 on the eval)")
for n in (10, 26, 50): print(f"  on {n:2} messages it scores perfectly {p_perfect(a, n):.1%} of the time")
print(f"  messages needed to catch at least one of its mistakes 95% of the time: {n_to_catch(a)}")
print("so on 10 dev messages a tie was no surprise (29%); I was wrong to choose on them, and the write-up says the eval helped choose")
print("\nhow many messages per option to tell two options apart (5% false alarm, 80% power):")
for p1, p2 in ((0.885, 1.0), (0.90, 0.95), (0.93, 0.95), (0.95, 0.96)): print(f"  {p1:.1%} against {p2:.1%}: {n_per_option(p1, p2):,} messages each")
print("being wrong well: say what you believed, what the data showed, what you changed, and the check that would have told you sooner")
