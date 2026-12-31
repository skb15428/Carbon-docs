# bookdata.py: this book's own content as data, for the interview-practice builds B37 to B42: the syllabus (volumes, modules, topics, levels) and, for every page, its interview-kit answer, its "what a senior adds" notes, its interview questions and its cheat-sheet tiles. Reads bookdata.json next to this file; builds it from the page sources if it's missing.
import json, os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, "bookdata.json")
SRC, BOOK = "/home/claude/ai-book", "/home/claude/carbon-docs-repo/ai-engineer/book.js"
JS = r"""
global.window = {}; require(process.argv[1]); const B = window.BOOKS['ai-engineer'], fs = require('fs'), out = {volumes: [], pages: {}};
for (const v of B.volumes) out.volumes.push({title: v.title, modules: v.modules.map(m => ({id: m.id, title: m.title, topics: m.topics.map(t => ({n: t.n, t: t.t, l: t.l, s: t.s}))}))});
for (const f of fs.readdirSync(process.argv[2]).filter(f => /^t\w+\.js$/.test(f))) {
  process.chdir(process.argv[2]); const P = require(process.argv[2] + '/' + f);
  out.pages[P.n] = {kit: P.kit && {h: P.kit.h, say: P.kit.say, fu: P.kit.fu}, senior: P.senior, qa: P.qa, tiles: P.tiles, one: P.summary && P.summary.one};
}
process.stdout.write(JSON.stringify(out));
"""
def load():
    if not os.path.exists(FILE):
        d = json.loads(subprocess.run(["node", "-e", JS, BOOK, SRC], capture_output=True, text=True, check=True).stdout); json.dump(d, open(FILE, "w"))
    d = json.load(open(FILE)); topics = []
    for vi, v in enumerate(d["volumes"], 1):
        for m in v["modules"]:
            for t in m["topics"]: topics.append(dict(t, volume=vi, vtitle=v["title"], module=m["id"], mtitle=m["title"], page=d["pages"].get(str(t["n"]))))
    return topics
words = lambda s: len(re.findall(r"[A-Za-z0-9’'₹%.,-]+", re.sub(r"<[^>]+>", "", s or "")))
