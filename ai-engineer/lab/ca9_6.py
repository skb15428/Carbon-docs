# Purpose: what does a page cost, really? Not only the model but also the people who look at the unsure ones, and the mistakes that slip through. Five ways, 3 million pages a day. Prices December 2026, $1 = ₹90.
PEOPLE, SEC, SLIP = 300 / 3600, 9, 150          # ₹ per second of a person, seconds per field, ₹ damage per wrong page that slips through (on average)
WAYS = {"people type it in": (0, 0, 0, 90, .010), "OCR + rules": (.135 * .55, .12, 1.4, 0, .012), "OCR + small language model": (.135 * .55 + .035, .06, 1.2, 0, .006), "vision model for every page": (.30, .05, 1.2, 0, .007), "router: PDF text, OCR, model if unsure": (.135 * .55 + .035 + .09 * .30, .03, 1.2, 0, .005), "the same, at night (half price)": ((.135 * .55 + .035 + .09 * .30) * .5, .03, 1.2, 0, .005)}          # (₹ machine, share of the pages looked at, fields each, seconds of typing, share wrong at the end)
def page(m, look, fields, typing, bad): p = (look * fields * SEC + typing) * PEOPLE; return m, p, bad * SLIP
if __name__ == "__main__":
    print("way                                    | machine | people | mistakes | ₹ per page | ₹ lakh a day")
    for n, w in WAYS.items(): m, p, s = page(*w); print(f"{n:38} | {m:7.3f} | {p:6.3f} | {s:8.2f} | {m + p + s:10.2f} | {(m + p + s) * 3e6 / 1e5:.0f}")
    m, p, s = page(*WAYS["router: PDF text, OCR, model if unsure"]); print(f"\nin the best way the mistakes are {s / (m + p + s):.0%} of the costs, the machine {m / (m + p + s):.0%}: another half percent of accuracy is worth more than any cheaper model")
