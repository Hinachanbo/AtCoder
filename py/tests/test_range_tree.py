import random
from _load import load

m = load("ds/range_tree")
random.seed(2)

for _ in range(400):
    n = random.randint(1, 30)
    c = random.choice([3, 10, 10**9])
    cand = [(random.randint(-c, c), random.randint(-c, c)) for _ in range(n)]
    rt = m.RangeTree()
    for p in cand:
        rt.add_point(*p)
    rt.build()
    w = {}
    for _ in range(60):
        if random.random() < 0.5:
            p = random.choice(cand)
            v = random.randint(-5, 5)
            w[p] = w.get(p, 0) + v
            rt.add(p[0], p[1], v)
        else:
            xl, xr = sorted((random.randint(-c, c + 1), random.randint(-c, c + 1)))
            yl, yr = sorted((random.randint(-c, c + 1), random.randint(-c, c + 1)))
            exp = sum(v for (x, y), v in w.items() if xl <= x < xr and yl <= y < yr)
            assert rt.sum(xl, yl, xr, yr) == exp
            exp = sum(v for (x, y), v in w.items() if x < xr and y < yr)
            assert rt.prefix_sum(xr, yr) == exp
rt = m.RangeTree()
rt.build()
assert rt.sum(-5, -5, 5, 5) == 0 and rt.prefix_sum(3, 3) == 0
print("ok")
