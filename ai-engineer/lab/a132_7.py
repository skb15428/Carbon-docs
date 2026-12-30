# Purpose: solution to the exercise: the DPO loss and GRPO's advantage by hand, checked with small numbers.
import math
def dpo_loss(better_now, better_start, worse_now, worse_start, beta=.1): d = beta * ((better_now - better_start) - (worse_now - worse_start)); return math.log(1 + math.exp(-d))
def advantage(points): m = sum(points) / len(points); s = math.sqrt(sum((p - m) ** 2 for p in points) / len(points)); return [0. if s < 1e-9 else (p - m) / s for p in points]
def signs(log):          # log: (likelihood better, worse, share of valid answers) over time → what's going on?
    b, w, v = log[-1]; return "stop: the form breaks" if v < .9 else "careful: the better one's becoming unlikely too" if b < -3 else "good" if b - w > 1 else "nothing's happening: more β or a higher learning rate"
if __name__ == "__main__":
    print("at the start:", round(dpo_loss(-20, -20, -22, -22), 3), "= ln 2 | better +1, worse −4:", round(dpo_loss(-19, -20, -26, -22, 1.), 3), "| the wrong way round:", round(dpo_loss(-24, -20, -21, -22, 1.), 3)); print("points 1, 1, 0.5, 0 →", [round(a, 2) for a in advantage([1, 1, .5, 0])], "| all the same →", advantage([.8, .8, .8])); [print(l, "→", signs([l])) for l in ((.3, -4, 1.), (-6., -30., .97), (-40., -90., .3), (.1, -.2, 1.))]; assert abs(dpo_loss(0, 0, 0, 0) - math.log(2)) < 1e-9 and advantage([.8] * 3) == [0., 0., 0.] and signs([(-40., -90., .3)]).startswith("stop")
