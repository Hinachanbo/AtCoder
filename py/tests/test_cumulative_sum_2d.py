import random

from _load import load

m = load("ds/cumulative_sum_2d")
random.seed(9)

for _ in range(300):
    h = random.randint(1, 8)
    w = random.randint(1, 8)
    g = [[random.randint(-9, 9) for _ in range(w)] for _ in range(h)]
    cs = m.CumulativeSum2D(g)
    im = m.Imos2D(h, w)
    ref = [[0] * w for _ in range(h)]
    for _ in range(30):
        i1 = random.randint(0, h)
        i2 = random.randint(i1, h)
        j1 = random.randint(0, w)
        j2 = random.randint(j1, w)
        exp = sum(g[i][j] for i in range(i1, i2) for j in range(j1, j2))
        assert cs.sum(i1, j1, i2, j2) == exp
        x = random.randint(-9, 9)
        im.add(i1, j1, i2, j2, x)
        for i in range(i1, i2):
            for j in range(j1, j2):
                ref[i][j] += x
    assert im.build() == ref

assert m.CumulativeSum2D([]).sum(0, 0, 0, 0) == 0
print("ok")
