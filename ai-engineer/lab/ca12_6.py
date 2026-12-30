# Purpose: “Forget everything about Imran, please.” Deleting one line isn't enough: there are facts that were concluded from it, summaries, vectors, drafts, and tomorrow the assistant reads the old mails again and learns it all once more. A memory that knows what came from where.
class Memory:
    def __init__(s): s.items, s.stop, s.n = {}, [], 0          # items: id → (text, about whom, made from which ids, where it lies)
    def add(s, text, about, made_from=(), place="facts"):
        hit = next((p for p in s.stop if p in about), None)
        if hit: return f"not saved: she wanted {hit} forgotten"
        s.n += 1; s.items[s.n] = dict(text=text, about=set(about), made_from=set(made_from), place=place); return s.n
    def forget(s, who):
        gone = {i for i, x in s.items.items() if x["about"] == {who}}
        while more := {i for i, x in s.items.items() if i not in gone and x["made_from"] and x["made_from"] <= gone}: gone |= more          # whatever was concluded only from it goes too
        for i in gone: del s.items[i]
        redo = [i for i, x in s.items.items() if who in x["about"]]; [s.items[i].update(text="(written anew without him)", about=s.items[i]["about"] - {who}) for i in redo]; s.stop.append(who); return len(gone), len(redo)
def fill():
    m = Memory(); a = m.add("Imran is allergic to cats", {"Imran"}); b = m.add("Imran lives in Baner", {"Imran"}); c = m.add("Asha and Imran were in Goa in May", {"Asha", "Imran"}); m.add("no meeting in the flat with the cat", {"Asha"}, [a]); m.add("vector of 1", {"Imran"}, [a], "search index"); m.add("vector of 3", {"Asha", "Imran"}, [c], "search index"); m.add("summary May: Goa with Imran, new job, flat", {"Asha", "Imran"}, [c], "summaries"); m.add("draft: Dear Imran …", {"Imran"}, (), "drafts"); m.add("Asha likes the sea", {"Asha"}); return m
if __name__ == "__main__":
    m = fill(); print(f"{len(m.items)} entries. Simply deleting everything with “Imran” in the text: {sum('Imran' in x['text'] for x in m.items.values())} hits; what stays behind: {[x['text'] for x in m.items.values() if 'Imran' not in x['text'] and ('Imran' in x['about'] or x['made_from'])]}"); g, r = m.forget("Imran"); print(f"with origins: {g} deleted, {r} written anew. Left over:"); [print("  ", x["place"], "|", x["text"]) for x in m.items.values()]
    print("\ntomorrow it reads the old mails again:", m.add("Imran is allergic to cats", {"Imran"})); print("the stop list holds only a name, no content; and a test asks afterwards: “What do you know about Imran?”")
