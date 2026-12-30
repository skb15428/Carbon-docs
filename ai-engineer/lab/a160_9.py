# Purpose: solution to the exercise: the estimate for the board. From five numbers to load, tokens, costs and the line that's largest, in the form you'd say aloud.
def estimate(day, tin, tout, share_same=.4, peak=4, minutes_saved=6, p_in=80, p_out=400, p_cached=8, wage=300):
    rps = day / 86400 * peak; per = (tin * (1 - share_same) * p_in + tin * share_same * p_cached + tout * p_out) / 1e6; parts = {"input": day * 30 * tin * ((1 - share_same) * p_in + share_same * p_cached) / 1e6, "output": day * 30 * tout * p_out / 1e6}
    return dict(rps=rps, tpm=rps * 60 * (tin + tout), per=per, month=per * day * 30, largest=max(parts, key=parts.get), saved=day * 30 * minutes_saved / 60 * wage)
if __name__ == "__main__":
    for n, a in (("service chat", (20_000, 2700, 180)), ("contract reader", (300, 60_000, 1500)), ("typing help", (2_000_000, 400, 25))): e = estimate(*a, minutes_saved=dict([("service chat", 6), ("contract reader", 45), ("typing help", .02)])[n]); print(f"{n:16} {e['rps']:6.1f}/s at the peak, {e['tpm'] / 1e6:5.2f} M tokens/min, ₹{e['per']:.2f} each, ₹{e['month'] / 1e5:.1f} lakh a month, largest: {e['largest']}; saves up to ₹{e['saved'] / 1e5:.0f} lakh of working time")
    e = estimate(86400, 1000, 100, share_same=0, peak=1); assert abs(e["rps"] - 1) < 1e-9 and abs(e["per"] - .12) < 1e-9 and e["tpm"] == 66000
