import random
from _load import load

m = load("ds/offline_rectangle")
random.seed(1)

for _ in range(400):
    n = random.randint(0, 30)
    q = random.randint(0, 30)
    c = random.choice([3, 10, 10**9])
    pts = [(random.randint(-c, c), random.randint(-c, c), random.randint(-5, 5)) for _ in range(n)]
    qs = []
    for _ in range(q):
        xl, xr = sorted((random.randint(-c, c + 1), random.randint(-c, c + 1)))
        yl, yr = sorted((random.randint(-c, c + 1), random.randint(-c, c + 1)))
        qs.append((xl, yl, xr, yr))
    exp = [sum(w for x, y, w in pts if xl <= x < xr and yl <= y < yr) for xl, yl, xr, yr in qs]
    assert m.static_rectangle_sum(pts, qs) == exp

# BASE（愚直に数える時刻ブロックの幅）を小さくして分割統治の経路も通す
for it in range(700):
    m.PointAddRectangleSum.BASE = random.choice([1, 2, 4, 8, 128])
    k = random.randint(0, 60) if it < 400 else random.randint(100, 400)
    c = random.choice([3, 10, 10**9])
    pr = m.PointAddRectangleSum()
    pts = []
    exp = []
    for _ in range(k):
        if random.random() < 0.5:
            p = (random.randint(-c, c), random.randint(-c, c), random.randint(-5, 5))
            pts.append(p)
            pr.add(*p)
        else:
            xl, xr = sorted((random.randint(-c, c + 1), random.randint(-c, c + 1)))
            yl, yr = sorted((random.randint(-c, c + 1), random.randint(-c, c + 1)))
            assert pr.query(xl, yl, xr, yr) == len(exp)
            exp.append(sum(w for x, y, w in pts if xl <= x < xr and yl <= y < yr))
    assert pr.solve() == exp
m.PointAddRectangleSum.BASE = 128

for _ in range(400):
    n = random.randint(0, 30)
    a = [random.randint(0, random.choice([2, 5, 100])) for _ in range(n)]
    qs = []
    for _ in range(random.randint(0, 30)):
        l, r = sorted((random.randint(0, n), random.randint(0, n)))
        qs.append((l, r))
    assert m.range_count_distinct(a, qs) == [len(set(a[l:r])) for l, r in qs]
assert m.range_count_distinct(["a", "b", "a"], [(0, 3), (0, 1), (1, 1)]) == [2, 1, 0]
print("ok")
