# codegen.py: the small local model used as a stand-in AI coding tool, plus a harness: ask for code, pull the code out of the reply, and run hidden tests on it in a separate process with a time limit. Five small Kaveri Home tasks with their tests. Used by build B32.
import json, re, subprocess, sys, tempfile, textwrap
from lab import chat
def generate(prompt, seed=0, temperature=0.7, max_tokens=400, system="You are a careful Python programmer. Reply with one Python code block."):
    return chat([{"role": "system", "content": system}, {"role": "user", "content": prompt}], max_tokens=max_tokens, temperature=temperature, seed=seed)
def extract(reply):
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", reply, re.S)
    return max(blocks, key=len) if blocks else reply
def run_tests(code, tests, timeout=10):
    """tests: list of (expression, expected) evaluated after the code; returns (passed, total, first failure)."""
    harness = code + "\n\n" + textwrap.dedent(f'''
import json as _j
_res = []
for _expr, _want in {tests!r}:
    try:
        _got = eval(_expr)
        _res.append([_got == _want, _expr, repr(_got)[:60]])
    except Exception as _e:
        _res.append([False, _expr, type(_e).__name__ + ": " + str(_e)[:50]])
print("@@" + _j.dumps(_res))
''')
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f: f.write(harness)
    try: out = subprocess.run([sys.executable, f.name], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired: return 0, len(tests), "timed out"
    line = next((l for l in out.stdout.splitlines() if l.startswith("@@")), None)
    if line is None: return 0, len(tests), (out.stderr.strip().splitlines() or ["no output"])[-1][:80]
    res = json.loads(line[2:]); bad = next((r for r in res if not r[0]), None)
    return sum(r[0] for r in res), len(res), (f"{bad[1]} → {bad[2]}" if bad else "")
from datetime import date
TASKS = {
    "inr": dict(vague="Write a Python function inr(amount) that formats an amount of rupees.",
                spec='''def inr(amount: float) -> str:
    """Format rupees the Indian way: ₹ sign, two decimals, commas after the first 3 digits and then every 2.
    inr(1234567.5) == "₹12,34,567.50"; inr(999) == "₹999.00"; negative: inr(-1500) == "-₹1,500.00". No libraries."""''',
                tests=[("inr(1234567.5)", "₹12,34,567.50"), ("inr(999)", "₹999.00"), ("inr(0)", "₹0.00"), ("inr(100000)", "₹1,00,000.00"), ("inr(-1500)", "-₹1,500.00"), ("inr(12.345)", "₹12.35")]),
    "order_id": dict(vague="Write a Python function order_id(text) that finds the order number in a message.",
                spec='''def order_id(text: str) -> str | None:
    """Return the first order number like KH-2026-88892 (KH, 4 digits, 5 digits) in text, upper-cased; None if there is none.
    order_id("where is kh-2026-88892?") == "KH-2026-88892"; order_id("no number") is None."""''',
                tests=[("order_id('Where is KH-2026-88892?')", "KH-2026-88892"), ("order_id('where is kh-2026-88892')", "KH-2026-88892"), ("order_id('no number here')", None),
                       ("order_id('KH-26-88892 and KH-2026-10417')", "KH-2026-10417"), ("order_id('KH-2026-888921')", None)]),
    "gst_total": dict(vague="Write a Python function gst_total(items) that works out the GST on an order.",
                spec='''def gst_total(items: list[tuple[float, int]], rate: float = 0.18) -> dict:
    """items are (unit_price, quantity). Return {"subtotal": ..., "gst": ..., "total": ...}, each rounded to 2 decimals; gst = subtotal × rate.
    gst_total([(100.0, 2), (50.5, 1)]) == {"subtotal": 250.5, "gst": 45.09, "total": 295.59}; an empty order gives zeros."""''',
                tests=[("gst_total([(100.0, 2), (50.5, 1)])", {"subtotal": 250.5, "gst": 45.09, "total": 295.59}), ("gst_total([])", {"subtotal": 0, "gst": 0, "total": 0}),
                       ("gst_total([(1000.0, 1)], rate=0.12)", {"subtotal": 1000.0, "gst": 120.0, "total": 1120.0}), ("gst_total([(0.1, 3)])", {"subtotal": 0.3, "gst": 0.05, "total": 0.35})]),
    "next_delivery_day": dict(vague="Write a Python function next_delivery_day(day, holidays) that gives the next day we can deliver.",
                spec='''from datetime import date, timedelta
def next_delivery_day(day: date, holidays: set[date]) -> date:
    """The first day strictly after `day` that is not a Sunday and not in holidays.
    next_delivery_day(date(2026, 12, 26), set()) == date(2026, 12, 28)  # 26th is Saturday, 27th Sunday"""''',
                tests=[("next_delivery_day(date(2026, 12, 26), set())", date(2026, 12, 28)), ("next_delivery_day(date(2026, 12, 28), set())", date(2026, 12, 29)),
                       ("next_delivery_day(date(2026, 12, 30), {date(2026, 12, 31)})", date(2027, 1, 1)), ("next_delivery_day(date(2026, 12, 26), {date(2026, 12, 28)})", date(2026, 12, 29))]),
    "mask_phone": dict(vague="Write a Python function mask_phone(text) that hides phone numbers in a message.",
                spec='''def mask_phone(text: str) -> str:
    """Hide Indian mobile numbers (10 digits starting 6–9, optionally after +91 or 0) leaving only the last 4 digits:
    mask_phone("call 9876543210") == "call XXXXXX3210"; mask_phone("+91 98765 43210 now") == "XXXXXX3210 now"; other numbers stay."""''',
                tests=[("mask_phone('call 9876543210')", "call XXXXXX3210"), ("mask_phone('+91 98765 43210 now')", "XXXXXX3210 now"), ("mask_phone('order 1234567890')", "order 1234567890"),
                       ("mask_phone('09876543210')", "XXXXXX3210"), ("mask_phone('no phone')", "no phone")]),
}
