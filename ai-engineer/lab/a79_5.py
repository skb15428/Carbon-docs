# Purpose: the exercise. Memory as a folder of small text files that the model itself reads and edits through one tool, as coding agents do. With four locks: no way out of the folder, a size limit, no overwriting of something newer, and no secrets.
import hashlib, re, shutil, tempfile
from pathlib import Path
class Folder:
    LIMIT, SECRET = 600, re.compile(r"\b(password|pin|otp)\b|\b\d{12,19}\b", re.I)
    def __init__(self, person): self.root = Path(tempfile.gettempdir()) / "memories" / re.sub(r"\W", "", person); shutil.rmtree(self.root, ignore_errors=True); self.root.mkdir(parents=True)
    def path(self, p):
        q = (self.root / p.lstrip("/")).resolve()
        if self.root.resolve() not in q.parents: raise ValueError("outside the memory folder")
        return q
    ver = staticmethod(lambda t: hashlib.sha256(t.encode()).hexdigest()[:8])
    def tool(self, command, path="", text="", old="", version=""):            # one tool, five commands; always answers with text for the model
        try:
            if command == "list": return "\n".join(f"{f.relative_to(self.root)}: {f.read_text().splitlines()[0][:60]}" for f in sorted(self.root.rglob("*.md"))) or "empty"
            q = self.path(path); now = q.read_text() if q.exists() else None
            if command == "read": return f"[version {self.ver(now)}]\n{now}" if now is not None else "error: no such file. Use list."
            if command == "delete": q.unlink(); return "deleted"
            if now is not None and version != self.ver(now): return f"error: the file has changed or you haven't read it. Read it first. [version {self.ver(now)}]"
            if command == "replace":
                if now is None or now.count(old) != 1: return f"error: “{old[:30]}” occurs {now.count(old) if now else 0} times, it has to be exactly once"
                new = now.replace(old, text)
            elif command == "append": new = (now or "") + text + "\n"
            else: return "error: commands are list, read, append, replace, delete"
            if self.SECRET.search(new): return "error: no passwords or long numbers in memory"
            if len(new) > self.LIMIT: return f"error: {len(new)} characters, at most {self.LIMIT}. Summarise first: merge or remove old lines"
            q.parent.mkdir(parents=True, exist_ok=True); q.write_text(new); return f"ok [version {self.ver(new)}]"
        except (ValueError, FileNotFoundError) as e: return f"error: {e if isinstance(e, ValueError) else 'no such file'}"
m = Folder("lata"); t = m.tool; show = lambda what, r: print(f"{what:44} → {r}".replace("\n", " ⏎ ")[:170])
show("append profile.md", t("append", "profile.md", "# Lata: who she is")); v = m.ver((m.root / "profile.md").read_text()); show("append city", r := t("append", "profile.md", "- lives in Pune (Jan 2026)", version=v)); v2 = r[-9:-1]
show("replace with an old version", t("replace", "profile.md", "Nashik (May 2026)", "Pune (Jan 2026)", version=v)); show("replace with the current one", t("replace", "profile.md", "Nashik (May 2026)", "Pune (Jan 2026)", version=v2)); show("read", t("read", "profile.md")); show("append people/meena.md", t("append", "people/meena.md", "# Meena: friend, allergic to peanuts"))
show("list (is always in the prompt)", t("list")); show("append ../../etc/passwd", t("append", "../../etc/passwd", "x")); show("append “password is moon”", t("append", "notes.md", "her password is moon")); show("append 700 characters", t("append", "long.md", "x" * 700)); show("delete people/meena.md", t("delete", "people/meena.md")); show("list", t("list"))
