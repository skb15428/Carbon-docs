# Purpose: a plan in one minute. From the size of the model, the cards and the length of the texts: the simplest way that fits, in the order in which you'd try it. For 7, 32, 70 and 400 billion weights.
def gb(n, how): return n / 1e9 * {"QLoRA": .52, "LoRA": 2.05, "everything": 12}[how]          # weights + learning, without the notes
def plan(n, cards, server=8, how="everything", mem=74, notes=10):          # the first line that fits is the answer
    one = gb(n, how) + notes
    if one <= mem: return "1 card" if cards == 1 else f"DDP, {cards} copies"
    need = lambda c: gb(n, how) / c + notes
    if cards == 1: return f"doesn't fit ({one:.0f} GB): LoRA, QLoRA or more cards"
    if cards <= server and need(cards) <= mem: return f"FSDP over {cards} cards ({need(cards):.0f} GB each)"
    if need(server) <= mem: return f"FSDP, {cards // server} copies of {server} cards" if n < 3e10 else f"FSDP over all {cards} cards ({need(cards):.0f} GB each)"
    if need(cards) > mem: return f"too few cards: at least {next(c for c in range(cards, 9999, server) if need(c) <= mem)}"
    return f"tensor parallel within each server ({server}) + FSDP or pipeline between {cards // server} servers ({need(cards):.0f} GB each)"
if __name__ == "__main__":
    print("model | cards | what is trained | plan"); [print(f"{int(n / 1e9):4}B | {c:5} | {h:15} | {plan(n, c, how=h)}") for n, c, h in ((7e9, 1, "everything"), (7e9, 1, "LoRA"), (7e9, 8, "everything"), (7e9, 8, "LoRA"), (32e9, 8, "everything"), (70e9, 1, "QLoRA"), (70e9, 8, "LoRA"), (70e9, 16, "everything"), (405e9, 16, "everything"), (405e9, 16, "LoRA"), (405e9, 512, "everything"))]
