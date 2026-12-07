import random

from _load import load

m = load("ds/fenwick_tree_2d")
random.seed(10)

for _ in range(300):
    h = random.randint(1, 9)
    w = random.randint(1, 9)
    a = [[0] * w for _ in range(h)]
    bit = m.FenwickTree2D(h, w)
    for _ in range(50):
        t = random.randrange(4)
        if t == 0:
            i = random.randrange(h)
            j = random.randrange(w)
            x = random.randint(-9, 9)
            a[i][j] += x
            bit.add(i, j, x)
        elif t == 1:
            i = random.randint(0, h)
            j = random.randint(0, w)
            assert bit.sum(i, j) == sum(a[p][q] for p in range(i) for q in range(j))
        elif t == 2:
            i1 = random.randint(0, h)
            i2 = random.randint(i1, h)
            j1 = random.randint(0, w)
            j2 = random.randint(j1, w)
            exp = sum(a[p][q] for p in range(i1, i2) for q in range(j1, j2))
            assert bit.range_sum(i1, j1, i2, j2) == exp
        else:
            i = random.randrange(h)
            j = random.randrange(w)
            assert bit.get(i, j) == a[i][j]
print("ok")
