# sdcorpus.py: a real document set for the RAG project: the System Design pages of Carbon Docs (162 HTML pages written for this site). Turns each page into clean sections (headings, lead lines, the step-by-step scene text, “Remember” bullets, tables, summary), keeps the interview questions apart as a held-out eval set, and cuts sections into overlapping chunks. Used by build B33.
import glob, html, json, os, re
PAGES = "/home/claude/carbon-docs-repo/system-design/pages"
def _text(fragment):
    fragment = re.sub(r"<(script|style|svg|pre|details)[\s\S]*?</\1>", " ", fragment)
    fragment = re.sub(r"<(br|/p|/li|/tr|/h\d|/div)>", "\n", fragment)
    return re.sub(r"[ \t]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()
def _json_after(s, name):
    i = s.find(f"const {name}=")
    if i < 0: return None
    start = i + len(f"const {name}="); depth = 0; inq = False; esc = False
    for j in range(start, len(s)):
        c = s[j]
        if inq:
            esc = (c == "\\" and not esc); inq = not (c == '"' and not esc) if c != "\\" else inq
            continue
        if c == '"': inq = True
        elif c in "[{": depth += 1
        elif c in "]}":
            depth -= 1
            if depth == 0:
                try: return json.loads(s[start:j + 1])
                except ValueError: return _js_fallback(name, s[start:j + 1])                 # older pages: a JavaScript literal, not JSON
    return None
def _js_strings(key, src):
    return [bytes(m.group(2), "utf8").decode("unicode_escape").encode("latin1").decode("utf8", "ignore") for m in re.finditer(rf"\b{key}:\s*(['\"])((?:\\.|(?!\1).)*)\1", src)]
def _js_fallback(name, src):
    if name == "QA": return [{"q": q, "a": a} for q, a in zip(_js_strings("q", src), _js_strings("a", src))]
    return {"_all": {"steps": [{"title": t, "what": w} for t, w in zip(_js_strings("title", src), _js_strings("what", src))]}}
def load():
    """Returns (sections, questions). sections: dicts with page, title, sid, heading, text, raw_chars; questions: dicts with page, q, a."""
    sections, questions = [], []
    for path in sorted(glob.glob(f"{PAGES}/*.html")):
        s = open(path, encoding="utf8").read(); page = os.path.basename(path)[:-5]
        title = _text(re.search(r"<h1[^>]*>([\s\S]*?)</h1>", s).group(1))
        scenes = _json_after(s, "SCENES") or {}; qa = _json_after(s, "QA") or []
        questions += [{"page": page, "q": x["q"], "a": x["a"], "g": x.get("g", "")} for x in qa]
        for m in re.finditer(r'<section class="band( topic)?" id="([\w-]+)">([\s\S]*?)</section>', s):
            sid, body = m.group(2), m.group(3)
            if sid in ("questions", "calculator", "cheat-sheet"): continue                 # Q&A held out; calculators and tiles aren’t prose
            h = re.search(r"<h2[^>]*>([\s\S]*?)</h2>", body); heading = _text(h.group(1)) if h else sid
            parts = [_text(body)]
            for st in scenes.get(sid, {}).get("steps", []):                                    # the scene’s step titles and explanations
                parts.append(" ".join(_text(st.get(k, "")) for k in ("title", "what", "say") if st.get(k)))
            text = re.sub(r"\n\s*\n+", "\n", "\n".join(p for p in parts if p)).strip()
            text = re.sub(r"^Subtopic \d+ of \d+\s*", "", text)
            sections.append({"page": page, "title": title, "sid": sid, "heading": heading, "text": text, "raw_chars": len(body)})
        if "_all" in scenes:                                                                   # step text we couldn’t tie to a section
            text = "\n".join(" ".join(_text(st.get(k, "")) for k in ("title", "what")) for st in scenes["_all"]["steps"])
            sections.append({"page": page, "title": title, "sid": "steps", "heading": "Step by step", "text": text, "raw_chars": len(text)})
    return sections, questions
def chunks(sections, words=180, overlap=40):
    out = []
    for sec in sections:
        w = sec["text"].split()
        for i in range(0, max(1, len(w) - overlap), words - overlap):
            piece = " ".join(w[i:i + words])
            if len(piece.split()) < 25 and i: continue
            out.append({**sec, "chunk": len(out), "text": piece, "ctx": f"{sec['title']} › {sec['heading']}"})
    return out
if __name__ == "__main__":
    secs, qs = load(); ch = chunks(secs)
    print(len({s['page'] for s in secs}), "pages", len(secs), "sections", len(ch), "chunks", len(qs), "questions")
    print(ch[100]["ctx"], "|", ch[100]["text"][:300])
