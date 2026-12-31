# Purpose: step 2: problem, options, decision, result. Each project told in four parts, with every number looked up in its write-up's tables rather than typed from memory, then timed out loud: a core of about 35 seconds, which the exercise grows into a 4-minute opening.
import re
from projects import ALL
def cell(k, label, col=1):                                                    # a number from the write-up's own table
    return next(r[col] for r in ALL[k]["rows"] if r[0].startswith(label))
first = lambda s: re.split(r"(?<=[.!?])\s", s)[0]
STORY = {
 "b33": ("Problem", first(ALL["b33"]["sec"]["Problem"]), "Options", f"keyword search (BM25, {cell('b33', 'BM25')} right page in the top 5), dense embeddings ({cell('b33', 'dense')}), the two fused ({cell('b33', 'hybrid (RRF)')}), or fused and reranked",
         "Decision", f"fused and reranked: {cell('b33', 'hybrid + rerank')} in the top 5 for {cell('b33', 'hybrid + rerank', 3)} ms a query; a cross-encoder as judge after the small model failed as one", "Result", f"answers right {cell('b33', 'Answers right')}; {cell('b33', 'Cost per 1,000')} per 1,000 questions, large / small model"),
 "b34": ("Problem", first(ALL["b34"]["sec"]["Problem"]), "Options", "a free agent loop that picks every tool, or a workflow graph where the model only reads and writes",
         "Decision", "the workflow graph, with limits in the MCP server and a signed approval above ₹10,000", "Result", f"{cell('b34', 'Tasks right')} of 26 tasks right against {cell('b34', 'Tasks right', 2)}; money paid wrongly {cell('b34', 'Money paid wrongly')} against {cell('b34', 'Money paid wrongly', 2)}"),
 "b35": ("Problem", first(ALL["b35"]["sec"]["Problem"]), "Options", "keep B34’s long prompt, or fine-tune a small adapter and serve it as an adapter or merged at 16, 8 or 4 bits",
         "Decision", "LoRA on the 4-bit weights, merged and served at 8 bits, because 4 bits erased the fine-tune", "Result", f"test {cell('b35', 'Test, all three')} → {cell('b35', 'Test, all three', 2)}; tokens in / out {cell("b35", "Tokens in")} → {cell("b35", "Tokens in", 2)}; ₹ per 1,000 {cell('b35', '₹ per 1,000')} → {cell('b35', '₹ per 1,000', 2)}")}
if __name__ == "__main__":
    for k, s in STORY.items():
        parts = list(zip(s[::2], s[1::2])); n = sum(len(v.split()) for _, v in parts)
        print(f"{ALL[k]['name']} ({n} words, {n / 150 * 60:.0f} s out loud):")
        for h, v in parts: print(f"  {h:9} {v}")
        print()
    print("this is the core: grow it to about 4 minutes with the why behind each part (the exercise), then stop and let the interviewer dig")
