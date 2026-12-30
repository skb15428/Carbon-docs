# Purpose: solution to the exercise: a kind of document as a table instead of code. Whoever wants to add a new one writes such a table; the program that checks the fields stays the same.
import re
NOTE = dict(kind="delivery note", fields=dict(number=dict(pattern=r"LS-\d{4,6}", need=True, sure=80), date=dict(pattern=r"\d\d\.\d\d\.20\d\d", need=True, sure=80), cartons=dict(pattern=r"\d{1,4}", need=True, sure=90), weight=dict(pattern=r"\d+(\.\d+)?", need=False, sure=60)), rules=[("cartons between 1 and 2,000", lambda f: 1 <= int(f["cartons"]) <= 2000), ("weight fits the cartons", lambda f: "weight" not in f or .1 <= float(f["weight"]) / int(f["cartons"]) <= 60)])
def judge(kind, got):          # got: {field: (value, how sure 0–100)} → ("through" | "person", what's to be looked at)
    look = []
    for n, r in kind["fields"].items():
        v, s = got.get(n, ("", 0))
        if not v: look += [f"{n}: missing"] if r["need"] else []
        elif not re.fullmatch(r["pattern"], v): look.append(f"{n}: “{v}” has the wrong form")
        elif s < r["sure"]: look.append(f"{n}: “{v}”, only {s} sure")
    if not look: f = {n: v for n, (v, _) in got.items() if v}; look = [t for t, ok in kind["rules"] if not ok(f)]
    return ("person", look) if look else ("through", [])
if __name__ == "__main__":
    ok = dict(number=("LS-20417", 96), date=("03.12.2026", 93), cartons=("12", 97), weight=("210", 88))
    for n, g in {"as it should be": ok, "no weight": {k: v for k, v in ok.items() if k != "weight"}, "O instead of 0": {**ok, "number": ("LS-2O417", 91)}, "blurred": {**ok, "cartons": ("12", 55)}, "weight impossible": {**ok, "weight": ("2100", 95)}}.items(): print(f"{n:18} → {judge(NOTE, g)}")
    assert judge(NOTE, ok) == ("through", []) and judge(NOTE, {**ok, "weight": ("2100", 95)})[1] == ["weight fits the cartons"] and judge(NOTE, {})[0] == "person"
