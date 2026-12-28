# Purpose: copying access rights from the source. Folders pass their rights on, groups lie inside groups. Works out for every document who may read it, and shows what happens when somebody leaves a group: which index notices at once, and which only at the next run?
import random
r = random.Random(1); PARENT = {"/": None, "/hr": "/", "/hr/salaries": "/hr", "/sales": "/", "/sales/india": "/sales", "/legal": "/"}; GRANTS = {"/": {"g:all"}, "/hr": {"g:hr"}, "/hr/salaries": {"u:meena", "g:payroll"}, "/sales": {"g:sales"}, "/legal": {"g:legal"}}; STOP = {"/hr", "/sales", "/legal", "/hr/salaries"}                  # STOP: here the rights of the folder above don't apply any more
MEMBER = {"g:all": {"g:hr", "g:sales", "g:legal", "u:guest", "u:sana"}, "g:hr": {"u:meena", "u:ravi"}, "g:payroll": {"u:lata"}, "g:sales": {"g:sales-india", "u:arjun"}, "g:sales-india": {"u:sana", "u:kabir"}, "g:legal": {"u:divya"}}
def readers(folder):                                                          # walk upwards until a folder says "only mine"
    out = set()
    while folder: out |= GRANTS.get(folder, set()); folder = None if folder in STOP else PARENT[folder]
    return out
def people(names): return set().union(*(people(MEMBER[n]) if n.startswith("g:") else {n} for n in names)) if names else set()
def groups_of(user): out = {user}; [out.add(g) for _ in range(5) for g, m in MEMBER.items() if m & out]; return out                                      # groups in groups: up to 5 levels
docs = {f"d{i}": r.choice(list(PARENT)) for i in range(5000)}
flat = {d: people(readers(f)) for d, f in docs.items()}; grouped = {d: readers(f) for d, f in docs.items()}                                                # two ways: single people, or the names of groups
print("may read (folder → people):"); [print(f"  {f:16} {sorted(x[2:] for x in people(readers(f)))}") for f in PARENT]
sees_flat = lambda u: {d for d, p in flat.items() if u in p}; sees_grouped = lambda u: (lambda g: {d for d, p in grouped.items() if p & g})(groups_of(u))
for u in ("u:meena", "u:sana", "u:guest"): assert sees_flat(u) == sees_grouped(u)
print(f"\nboth ways agree. Sana sees {len(sees_flat('u:sana')):,} of {len(docs):,} documents, entries per document: people {sum(map(len, flat.values())) / 5000:.1f}, groups {sum(map(len, grouped.values())) / 5000:.1f}")
MEMBER["g:sales-india"].remove("u:sana"); allowed = len(sees_grouped("u:sana")); print(f"\nSana leaves the sales department and may now see only {allowed:,} general documents. Before the next run of the intake she sees:"); print(f"  index with single people: {len(sees_flat('u:sana')):5,} documents   ← wrong until all {sum('g:sales' in g for g in grouped.values()):,} documents have been written anew\n  index with group names:   {len(sees_grouped('u:sana')):5,} documents   ← right at once: her groups are looked up at every question")
