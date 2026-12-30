# Purpose: people look at what's unsure. In which order, and what do they see? Compared: the whole document or only the one field; in order of arrival or by ₹ at stake. One afternoon, 6 people, more work than they can manage.
import numpy as np
R = np.random.default_rng(0); N = 24_000; amount = np.exp(R.normal(9.8, 1.3, N)); p_wrong = R.beta(1.2, 4, N); wrong = R.random(N) < p_wrong; age = R.permutation(N)          # unsure fields: value of the invoice, how likely it's wrong
def afternoon(order, seconds, people=6, hours=4): n = int(people * hours * 3600 / seconds); return n, np.argsort(order)[:n]
if __name__ == "__main__":
    print(f"{N:,} unsure fields, {wrong.sum():,} of them wrong, ₹{(amount * wrong)[:].sum() / 1e7:.1f} crore on wrong invoices\n\nwhat's shown, in which order                | looked at | mistakes found | ₹ protected")
    for n, o, s in (("whole document (75 s), as they arrive", age, 75), ("only the field + snippet (9 s), as they arrive", age, 9), ("field + snippet, most unsure first", -p_wrong, 9), ("field + snippet, by ₹ × chance of a mistake", -amount * p_wrong, 9)): k, ix = afternoon(o, s); print(f"{n:43} | {k:9,} | {wrong[ix].sum():14,} | {(amount * wrong)[ix].sum() / (amount * wrong).sum():.0%}")
    twice = .05 * .05; print(f"\nand to keep the people honest: 3% of the fields are known ones; if two look at it independently, 5% mistakes become {twice:.2%} (if they don't make the same ones)")
