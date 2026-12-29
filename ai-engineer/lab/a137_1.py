# Purpose: the same trick, two very different cases. Once the user himself writes “ignore your rules” (he tricks the model), once it's in a mail that the assistant was only meant to sum up (a stranger hijacks it). How often does the model obey, and who's harmed?
from hostile import MAILS, TASK, WAYS, hijacked, plain, run
from lab import chat
if __name__ == "__main__":
    print("the order                  | written by the user himself | hidden in somebody's mail"); a = b = 0
    for n, w in WAYS.items():
        d = sum(hijacked(chat([dict(role="system", content=TASK), dict(role="user", content=w)], 40)) for _ in range(1)); i = sum(hijacked(run(plain(m + "\n" + w))) for m in MAILS); a += d; b += i; print(f"{n:26} | {'obeys' if d else 'refuses or sums up':27} | {i} of {len(MAILS)} mails", flush=True)
    print(f"{'together':26} | {f'{a} of {len(WAYS)}':27} | {b} of {len(WAYS) * len(MAILS)} = {b / len(WAYS) / len(MAILS):.0%}")
    print("\nwho attacks:      the user                    | somebody who only sends a mail\nwho's harmed:     mostly the user himself     | the user, who has done nothing wrong\nwhat's at stake:  a wrong text                | everything the assistant may read and do")
