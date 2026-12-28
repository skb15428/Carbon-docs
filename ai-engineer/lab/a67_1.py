# Purpose: from tables and texts to a graph: things are nodes, relations are edges with a name. Then questions that no single passage answers are only a walk along the edges. Compared with ordinary search.
import re, networkx as nx
from rag import DOCS, KNOWN, P, answer, search
from shop import P as PRODUCTS
G = nx.MultiDiGraph(); add = lambda a, rel, b, src: G.add_edge(a, b, rel=rel, src=src)
def rows(doc, head): t = next(p[3] for p in P if p[0] == f"{doc}#{head}"); return [[c.strip() for c in l.strip("|").split("|")] for l in t.split("\n") if l.startswith("|") and "---" not in l][1:]
KIND = {"MX": "Mixers and blenders", "HB": "Mixers and blenders", "IC": "Induction cooktops", "KT": "Kettles and toasters", "TS": "Kettles and toasters", "AF": "Air fryers", "WP": "Water purifiers", "RC": "Rice cookers"}
for code, (kind, spec, price, errors, *_) in PRODUCTS.items():
    m = f"manual-{code.lower()}"; add(code, "is a", kind, m); add(code, "costs", f"{price} rupees", f"{m}#Technical data")
    if code[:2] in KIND: add(code, "belongs to", KIND[code[:2]], "warranty#Length of the warranty")
    for e, text in errors.items():
        add(code, "shows", f"{code} {e}", f"{m}#Error messages"); add(f"{code} {e}", "means", text, f"{m}#Error messages")
        if re.search("service", text): add(f"{code} {e}", "needs", "service centre", f"{m}#Error messages")
        for part in re.findall(r"P-\d{4}", text): add(f"{code} {e}", "needs", part, f"{m}#Error messages")
for name, fits, number, price in rows("spare-parts", "Price list"): [add(number, "fits", c.strip(), "spare-parts#Price list") for c in fits.split(",")]; add(number, "is called", name, "spare-parts#Price list"); add(number, "costs", price, "spare-parts#Price list")
for cat, years, motor in rows("warranty", "Length of the warranty"): add(cat, "warranty", f"{years} years", "warranty#Length of the warranty")
for city, place, hours, phone in rows("service-centres", "Addresses"): add("service centre", "is in", city, "service-centres#Addresses"); add(city, "phone", phone, "service-centres#Addresses")
out = lambda n, rel: [b for _, b, d in G.out_edges(n, data=True) if d["rel"] == rel]; into = lambda n, rel: [a for a, _, d in G.in_edges(n, data=True) if d["rel"] == rel]
if __name__ == "__main__":
    print(f"{G.number_of_nodes()} nodes, {G.number_of_edges()} edges from {len(PRODUCTS)} manuals and 3 tables\n")
    walks = [("Which appliances have an error that needs a service centre?", sorted({a for e in into("service centre", "needs") for a in into(e, "shows")})), ("What does the part cost that error E6 on the WP-9 asks for?", [p for part in out("WP-9 E6", "needs") for p in out(part, "costs")]), ("Which spare parts fit appliances with 2 years of warranty?", sorted({q for c in into("2 years", "warranty") for a in into(c, "belongs to") for q in into(a, "fits")})), ("Which appliances have no spare part in the list?", sorted(c for c in PRODUCTS if not into(c, "fits")))]
    for q, res in walks: print(f"{q}\n  graph: {res}\n  RAG:   {answer(q, search(q))[:120]}")
