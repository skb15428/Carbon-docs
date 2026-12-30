# Purpose: “every morning at seven”. Sounds easy. But: seven o'clock where? What if the server was off at seven? And what does it cost to look for new mail every minute, for a million people? Three small calculations with the calendar of a user in New York.
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
def naive(start, days): return [start + timedelta(hours=24 * i) for i in range(days)]          # always 24 hours later
def local(day, days, zone, hour=7): z = ZoneInfo(zone); return [(datetime(*day, hour, tzinfo=z) + timedelta(days=i)).astimezone(timezone.utc) for i in range(days)]          # always 7 o'clock on the wall
class Runner:          # may be started again and again; every day at most once, and what's too old isn't made up for
    def __init__(s): s.done = set()
    def tick(s, user, now, zone, late=3): t = now.astimezone(ZoneInfo(zone)); key = (user, t.date()); ok = 7 <= t.hour < 7 + late and key not in s.done; s.done |= {key} if ok else set(); return ok
if __name__ == "__main__":
    z = "America/New_York"; s = datetime(2026, 10, 30, 7, tzinfo=ZoneInfo(z)).astimezone(timezone.utc); show = lambda L: [x.astimezone(ZoneInfo(z)).strftime("%d.%m. %H:%M") for x in L]; print("clocks go back on 1 November:\n   +24 hours:     ", show(naive(s, 4)), "\n   7 on the wall: ", show(local((2026, 10, 30), 4, z)))
    r = Runner(); T = [datetime(2026, 11, 2, h, m, tzinfo=ZoneInfo(z)) for h, m in ((6, 59), (7, 0), (7, 1), (9, 30))]; print("\nchecks at 6:59, 7:00, 7:01, 9:30 →", [r.tick("Asha", t, z) for t in T]); r2 = Runner(); print("server off until 9:30 →", r2.tick("Asha", T[3], z), "| off until 14:00 →", Runner().tick("Asha", datetime(2026, 11, 2, 14, tzinfo=ZoneInfo(z)), z), "(a morning brief at two in the afternoon is of no use to anybody)")
    U, mails = 1_000_000, 45; small = 900 * 9e-6 + 40 * 45e-6; print(f"\n1 million users, {mails} mails a day each:"); [print(f"   {n:52} {c:,.0f} calls a day, ₹{r / 1e5:,.1f} lakh a day") for n, c, r in (("look every minute, model reads everything", U * 1440, U * mails * small + U * 1440 * .00002), ("the mailbox reports new ones, model reads all", U * mails, U * mails * small), ("+ a simple filter first (newsletters, notices): 70%", U * mails, U * mails * .3 * small), ("+ only sorted when somebody needs it (morning, noon)", U * 2, U * mails * .3 * small * .6))]
