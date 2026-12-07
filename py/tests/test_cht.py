import random
from _load import load

m = load("ds/cht")
random.seed(6)

# 傾き単調 CHT
for case in range(600):
    is_min = random.random() < 0.5
    w = random.choice([3, 20, 10**9])
    k = random.randrange(1, 15)
    slopes = sorted(random.randrange(-w, w + 1) for _ in range(k))
    if random.random() < 0.5:
        slopes.reverse()
    cht = m.ConvexHullTrick(is_min)
    lines = []
    for a in slopes:
        b = random.randrange(-w, w + 1)
        cht.add(a, b)
        lines.append((a, b))
        for _ in range(4):
            x = random.randrange(-w, w + 1)
            vals = [p * x + q for p, q in lines]
            assert cht.query(x) == (min(vals) if is_min else max(vals))

# Li Chao Tree
for case in range(600):
    is_min = random.random() < 0.5
    w = random.choice([3, 20, 10**9])
    xs = [random.randrange(-w, w + 1) for _ in range(random.randrange(1, 12))]
    lct = m.LiChaoTree(xs, is_min)
    lines = []
    for _ in range(25):
        t = random.randrange(3)
        if t == 0:
            a = random.randrange(-w, w + 1)
            b = random.randrange(-w, w + 1)
            lct.add_line(a, b)
            lines.append((a, b, -10**18, 10**18))
        elif t == 1:
            a = random.randrange(-w, w + 1)
            b = random.randrange(-w, w + 1)
            l = random.randrange(-w - 1, w + 2)
            r = random.randrange(-w - 1, w + 2)
            if l > r:
                l, r = r, l
            lct.add_segment(a, b, l, r)
            lines.append((a, b, l, r))
        else:
            x = random.choice(xs)
            vals = [a * x + b for a, b, l, r in lines if l <= x < r]
            if vals:
                exp = min(vals) if is_min else max(vals)
            else:
                exp = lct.INF if is_min else -lct.INF
            assert lct.query(x) == exp
print("ok")
