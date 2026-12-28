# pics.py: small drawn pictures for practising (shapes, colours, places), with the right description to go with each. Used by the pages 98 and 101. Needs numpy and opencv-python.
import cv2, numpy as np
SHAPES = ["circle", "square", "triangle", "cross"]; COLOURS = {"red": (225, 60, 55), "blue": (60, 100, 230), "green": (60, 180, 80), "yellow": (240, 200, 50)}
def paint(img, shape, colour, x, y, r):          # one shape with its centre at (x, y) and radius r
    c = COLOURS[colour]; x, y, r = int(x), int(y), int(r)
    if shape == "circle": cv2.circle(img, (x, y), r, c, -1, cv2.LINE_AA)
    elif shape == "square": cv2.rectangle(img, (x - r + 1, y - r + 1), (x + r - 1, y + r - 1), c, -1)
    elif shape == "triangle": cv2.fillPoly(img, [np.array([[x, y - r], [x + r, y + r - 1], [x - r, y + r - 1]])], c, cv2.LINE_AA)
    else: w = max(1, r // 3); cv2.rectangle(img, (x - r + 1, y - w), (x + r - 1, y + w), c, -1); cv2.rectangle(img, (x - w, y - r + 1), (x + w, y + r - 1), c, -1)
    return img
def paper(size=32): return np.full((size, size, 3), 245, np.uint8)
def one(rng, size=32, shape=None, colour=None, r=None):          # a picture with one shape: (picture, shape, colour)
    s, c = shape or SHAPES[rng.integers(4)], colour or list(COLOURS)[rng.integers(4)]; r = r or rng.integers(size // 7, size // 4); return paint(paper(size), s, c, *rng.integers(r + 1, size - r - 1, 2), r), s, c
def two(rng, size=32, what=None):          # two shapes side by side: (picture, (colour, shape) left, (colour, shape) right)
    k = list(COLOURS)
    if what is None:
        what = [(k[rng.integers(4)], SHAPES[rng.integers(4)]) for _ in range(2)]
        while what[0] == what[1]: what[1] = (k[rng.integers(4)], SHAPES[rng.integers(4)])
    img = paper(size); r = size // 6
    for i, (c, s) in enumerate(what): paint(img, s, c, size * (.27 + .46 * i) + rng.integers(-1, 2), size / 2 + rng.integers(-size // 5, size // 5 + 1), r)
    return img, *what
def many(rng, n, size=48, r=3):          # n circles that don't touch
    img = paper(size); P = []
    while len(P) < n:
        p = rng.integers(r + 1, size - r - 1, 2)
        if all(np.hypot(*(p - q)) > 2 * r + 2 for q in P): P.append(p); paint(img, "circle", "blue", *p, r)
    return img
def tensor(imgs): import torch; return torch.tensor(np.stack(imgs), dtype=torch.float32).permute(0, 3, 1, 2) / 127.5 - 1          # (N, 3, height, width), values from -1 to 1
