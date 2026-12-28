# Purpose: the exercise: a capacity planner that goes all the way from users to rupees, says which assumption matters most, and warns if the plan has no reserve.
import math
BASE = dict(users=50_000, per_day=4, busy_hour=2.5, busy_minutes=1.5, server=3.7, spare=1, cards=2, usd=3.99, rupee=90, night=.4)          # server: people per second one server manages in time; night: share of the servers that can be switched off on average
def plan(**k):
    a = {**BASE, **k}; day = a["users"] * a["per_day"]; peak = day / 86400 * a["busy_hour"] * a["busy_minutes"]; need = math.ceil(peak / a["server"]); n = need + a["spare"]; hour = n * a["cards"] * a["usd"] * a["rupee"]; cost = hour * 24 * (1 - a["night"] * (n > 2)); warn = []
    if a["spare"] < 1: warn.append("one failure and it's too few")
    if peak / (n * a["server"]) > .8: warn.append("over 80% busy at the peak")
    if peak / (n * a["server"]) < .2: warn.append("mostly idle: an interface is probably cheaper")
    return dict(day=day, peak=round(peak, 1), servers=n, cards=n * a["cards"], per_day=round(cost), per_question=round(cost / day, 3), warn=warn)
def matters(by=.3):          # change every assumption by 30%: how much does the price per day change?
    b = plan()["per_day"]; return sorted(((k, round(plan(**{k: BASE[k] * (1 + by) if k != "spare" else 2})["per_day"] / b - 1, 2)) for k in ("users", "per_day", "busy_hour", "server", "usd", "spare")), key=lambda x: -abs(x[1]))
if __name__ == "__main__":
    for n, k in (("as planned", {}), ("ten times the users", dict(users=500_000)), ("a tenth", dict(users=5_000)), ("without a spare", dict(spare=0))): print(f"{n:20} → {plan(**k)}")
    print("each assumption 30% higher (spare: 2 instead of 1) changes the price by:", ", ".join(f"{k} {v:+.0%}" for k, v in matters())); p = plan(); assert p["peak"] == 8.7 and p["servers"] == 4 and plan(spare=0)["warn"]; assert plan(users=500_000)["per_question"] < p["per_question"]; print("all checks passed")
