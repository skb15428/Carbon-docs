# Purpose: 50 million PDFs, 400 million pages. Which page goes which way: read the text that's in it, simple OCR, or a model that sees? The sorter costs nearly nothing and decides about crores.
KINDS = [("text inside, simple", .58), ("text inside, tables", .14), ("scanned, clean", .19), ("scanned, crooked / handwriting", .09)]
WAYS = {"text layer": (.0004, 400, dict(zip([k for k, _ in KINDS], (.99, .71, 0, 0)))), "OCR + layout": (.05, 6, dict(zip([k for k, _ in KINDS], (.98, .93, .95, .62)))), "vision model": (.18, 1.2, dict(zip([k for k, _ in KINDS], (.99, .97, .98, .91))))}          # ₹ per page, pages a second and worker, share of pages read well
PAGES = 400e6
def plan(route): return sum(s * WAYS[route[k]][0] for k, s in KINDS) * PAGES, sum(s * WAYS[route[k]][2][k] for k, s in KINDS), sum(s / WAYS[route[k]][1] for k, s in KINDS) * PAGES
if __name__ == "__main__":
    names = [k for k, _ in KINDS]; P = {"text layer for all": ["text layer"] * 4, "OCR for all": ["OCR + layout"] * 4, "vision model for all": ["vision model"] * 4, "sorted by kind of page": ["text layer", "OCR + layout", "OCR + layout", "vision model"]}
    print("way                     | ₹ for 400 million pages | pages read well | with 300 workers")
    for n, w in P.items(): c, g, t = plan(dict(zip(names, w))); print(f"{n:23} | ₹{c / 1e7:8.2f} crore         | {g:15.1%} | {t / 300 / 86400:.1f} days")
    print("\nhow does the sorter know? characters per page < 50 → scanned; many short lines in columns → table; OCR sure of less than 80% → vision model. 0.1 ms per page")
