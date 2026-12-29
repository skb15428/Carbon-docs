# Purpose: which class of risk does a system belong to under the EU AI Act? A few questions in the right order, ten example systems, and the dates by which something has to be done (as of December 2026). A first sorting, not legal advice.
from datetime import date
FORBIDDEN = {"scores people's social behaviour", "reads emotions at work or school", "manipulates vulnerable people", "collects faces from the internet"}
HIGH = {"hiring", "credit", "school marks", "medical device", "public benefits", "police", "critical infrastructure"}
def sort(s):
    if s["does"] & FORBIDDEN: return "forbidden", date(2025, 2, 2)
    if s["field"] in HIGH: return ("high risk", date(2028, 8, 2) if s["field"] == "medical device" else date(2027, 12, 2)) if s["decides"] else ("only a preparation: note down why", date(2027, 12, 2))
    if s["does"] & {"talks to people", "makes pictures, sound, text"}: return "tell people", date(2026, 8, 2)
    return "no special duties", None
S = lambda field, decides, *does: dict(field=field, decides=decides, does=set(does))
SYSTEMS = {"shop chat": S("shop", False, "talks to people"), "sorting applications": S("hiring", True), "rewriting a job advert": S("hiring", False), "credit decision": S("credit", True), "product pictures by AI": S("shop", False, "makes pictures, sound, text"), "spam filter": S("office", True), "tired or angry? in the call centre": S("office", True, "reads emotions at work or school"), "marking exams": S("school marks", True), "helper for X-ray pictures": S("medical device", True), "forecast for the warehouse": S("shop", True)}
if __name__ == "__main__":
    t = date(2026, 12, 28); print(f"{'system':36} | class                             | from when")
    for n, s in SYSTEMS.items(): c, d = sort(s); print(f"{n:36} | {c:33} | {'–' if d is None else str(d) + (' (already)' if d <= t else f' (in {(d - t).days} days)')}")
    print("\nhighest fines: forbidden 35 million euros or 7% of turnover, other duties 15 million or 3%\nit also counts for a company in Pune if people in the EU use the result")
