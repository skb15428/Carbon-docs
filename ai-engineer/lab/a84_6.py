# Purpose: why more questions can be less safe. An agent carries out 200 actions a day, 2 of them would be harmful. People look more carefully the fewer questions they get. A calculation; the curve of attention is assumed, set so that it fits what Anthropic reported in August 2026 (13.6% of dangerous commands noticed on average, about 5% after 50 questions).
import math
ACTIONS, BAD, SECONDS = 200, 2, 12
sees = lambda asked: .04 + .56 * math.exp(-asked / 13)                       # share of harmful ones that a person notices at their n-th question of the day
def day(name, ask_share, filter_hit, wall):                                  # which share of the harmless actions is asked about; how many of the harmful ones land among the questions; how many a wall stops anyway
    asked = ask_share * (ACTIONS - BAD) + filter_hit * BAD * (1 - wall); per = sum(sees(i) for i in range(round(asked))) / max(1, round(asked)); through = BAD * (1 - wall) * (1 - filter_hit * per)
    print(f"{name:52} {asked:5.0f} | {per:9.0%} | {through:6.2f} per day | {asked * SECONDS / 60:4.0f} min")
print("at which question are harmful ones still noticed? " + ", ".join(f"{i}th {sees(i):.0%}" for i in (1, 10, 25, 50, 100))); print(f"{'':52} questions | noticed there | harmful get through | person")
day("nobody is asked", 0, 0, 0); day("everything is asked about", 1, 1, 0); day("a list of harmless commands isn't asked about", .3, 1, 0); day("only what a checker finds risky (89% of the harmful)", .03, .89, 0); day("a sandbox stops 90%, everything else is asked about", .15, 1, .9); day("sandbox + checker", .03, .89, .9)
