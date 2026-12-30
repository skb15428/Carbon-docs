# Purpose: step 4: tests for the server, run in the same process in about a second. A snapshot of what the server offers, edge cases, rights, and ten questions whose right section must be found. Then one small change that would break every client.
import asyncio, hashlib, io, json, unittest
from mcp import Client
import b14_1
SNAPSHOT = None
from shop import Q
GOLD = [(q, w[0]) for q, a, w, kind in Q if kind == "plain"][:10]          # ten ordinary questions and the section with the answer
def run(coro): return asyncio.run(coro)
async def offer(): 
    async with Client(b14_1.hb) as c: T = (await c.list_tools()).tools; return {t.name: t.input_schema for t in T}
async def call(name, args):
    async with Client(b14_1.hb) as c: return await c.call_tool(name, args)
class Server(unittest.TestCase):
    def test_1_offer_unchanged(self): self.assertEqual(hashlib.sha256(json.dumps(run(offer()), sort_keys=True).encode()).hexdigest()[:12], SNAPSHOT, "the tools or their arguments changed: every client that knows the old names breaks")
    def test_2_search_returns_k(self): r = run(call("search_handbook", {"question": "refund", "k": 3})); self.assertEqual(len(r.structured_content["result"]), 3)
    def test_3_bad_id_says_what_to_do(self): r = run(call("read_section", {"id": "nope"})); self.assertTrue(r.is_error); self.assertIn("search_handbook", r.content[0].text)
    def test_4_no_staff_for_customers(self): r = run(call("search_handbook", {"question": "goodwill a team leader may give", "k": 8})); self.assertFalse(any(x["id"].startswith("support-guide") for x in r.structured_content["result"]))
    def test_5_old_version_never(self): r = run(call("search_handbook", {"question": "return window days", "k": 8})); self.assertFalse(any("2025" in x["id"] for x in r.structured_content["result"]))
    def test_6_gold_questions(self): hit = sum(want in [x["id"] for x in run(call("search_handbook", {"question": q})).structured_content["result"]] for q, want in GOLD); self.assertGreaterEqual(hit, 9, f"only {hit} of 10")
if __name__ == "__main__":
    ids = {p[0] for p in b14_1.lib().parts}; missing = [w for _, w in GOLD if w not in ids]; assert not missing, missing
    SNAPSHOT = hashlib.sha256(json.dumps(run(offer()), sort_keys=True).encode()).hexdigest()[:12]; print("snapshot of the offer:", SNAPSHOT)
    r = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Server)); print(f"→ {r.testsRun} tests, {len(r.failures) + len(r.errors)} failed, {r.testsRun - len(r.failures) - len(r.errors)} passed\n")
    print("now someone renames the argument question → query, “clearer”:"); f = b14_1.search_handbook; t = b14_1.hb._tool_manager._tools if hasattr(b14_1.hb, "_tool_manager") else None
    def search_handbook(query: str, k: int = 4) -> list[dict[str, str]]:
        """Find the sections of the shop's handbook that answer a question. Returns id, title and the first words of each."""
        return f(query, k)
    b14_1.hb.remove_tool("search_handbook") if hasattr(b14_1.hb, "remove_tool") else None; b14_1.hb.tool()(search_handbook)
    r = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(unittest.defaultTestLoader.loadTestsFromTestCase(Server)); print(f"→ {r.testsRun} tests, {len(r.failures) + len(r.errors)} failed:", ", ".join(str(x[0]).split()[0][7:] for x in r.failures + r.errors)); print("   the first one says why:", r.failures[0][1].strip().splitlines()[-1][:110] if r.failures else "")
