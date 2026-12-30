# Purpose: a job that runs for minutes, not seconds. The user wants to know how far it is, changes his mind after 6 minutes (“only towns with under 30 hours of transport, please”), or has only five minutes. A loop that reads its letterbox between two steps; what's already been found stays.
from cityweb import THING, TOWN, world
def job(inbox, deadline=900, step=9.):          # inbox: [(second, message)]; every step fills one cell
    W, board, t, say = world(), {}, 0., []; todo = [(c, k) for k in ("transport", "rent", "population", "income", "rivals", "growth") for c in TOWN]; out, box = set(), list(inbox); say.append((0, f"Plan: {len(todo)} cells, about {len(todo) * step / 60:.0f} minutes. Beginning with transport."))
    while todo:
        while box and box[0][0] <= t:          # between two steps: anything new?
            _, m = box.pop(0)
            if m[0] == "only": new = {c for c in TOWN if board.get((c, m[1]), 0) > m[2]}; before = len(todo); out |= new; todo = [x for x in todo if x[0] not in out]; say.append((t, f"All right, without {', '.join(sorted(new))}. {before - len(todo)} cells fewer, {len(board)} filled ones stay."))
            if m[0] == "how far?": say.append((t, f"{len(board)} of {len(board) + len(todo)} cells, about {len(todo) * step / 60:.0f} minutes left. So far the lowest rent: {min((v, c) for (c, k), v in board.items() if k == 'rent')[1] if any(k == 'rent' for _, k in board) else 'not known yet'}."))
        if t + step > deadline: say.append((t, f"Time's up: report with {len(board)} cells, {len(todo)} open ones are named: {', '.join(sorted({k for _, k in todo}))}.")); break
        c = todo.pop(0); board[c] = W[c]; t += step
    else: say.append((t, f"Finished: all {len(board)} cells."))
    return say, board
if __name__ == "__main__":
    for name, I, d in (("nobody interferes", [], 900), ("change of mind after 6 minutes", [(200, ("how far?",)), (360, ("only", "transport", 30))], 900), ("no time: 5 minutes", [], 300)): S, B = job(I, d); print(f"{name}:"); [print(f"   {int(t) // 60:2}:{int(t) % 60:02}  {m}") for t, m in S]
