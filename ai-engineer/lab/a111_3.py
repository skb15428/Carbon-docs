# Purpose: the notes have to move from the reader to the writer. How large are they, how long does it take over which cable, and what does the user notice of it? Sent only when everything's been read, or layer by layer while the reading's still going on.
KV, READ, LAYERS = .328 / 1000, 71e-6, 80          # GB per token, seconds per token to read, number of layers (70B model)
def wait(tokens, gbs, layered): size = tokens * KV; read = tokens * READ; one = size / LAYERS / gbs; return (size / gbs if not layered else max(one, size / gbs - read * (LAYERS - 1) / LAYERS)) + .002          # layered: the notes of layer 1 are already travelling while layer 2 is being calculated. What's left at the end is what the user waits for
if __name__ == "__main__":
    print("question | notes   | reading | network 100 Gbit: after / layer by layer | InfiniBand 400 Gbit | NVLink (450 GB/s)")
    for n in (500, 4000, 16000, 64000): print(f"{n:8,} | {n * KV:4.1f} GB | {n * READ * 1000:5,.0f} ms | " + " | ".join(f"{wait(n, b, False) * 1000:8,.0f} / {wait(n, b, True) * 1000:6,.0f} ms" for b in (12.5, 50, 450)))
    print(f"\nfrom {KV / READ:.1f} GB/s on the cable is quicker than the reading: then, layer by layer, the user notices nothing\nhow much is on the road? 10 people/s with 4,000 tokens: {10 * 4000 * KV:.1f} GB a second, all the time")
