import random

from _load import load

m = load("ds/fenwick_tree")
random.seed(3)

# FenwickTree
for _ in range(400):
    n = random.randint(0, 20)
    if random.random() < 0.5:
        a = [random.randint(-9, 9) for _ in range(n)]
        bit = m.FenwickTree(n, a)
    else:
        a = [0] * n
        bit = m.FenwickTree(n)
    for _ in range(40):
        t = random.randrange(4)
        if t == 0 and n:
            i = random.randrange(n)
            x = random.randint(-9, 9)
            a[i] += x
            bit.add(i, x)
        elif t == 1:
            r = random.randint(0, n)
            assert bit.sum(r) == sum(a[:r])
        elif t == 2:
            l = random.randint(0, n)
            r = random.randint(l, n)
            assert bit.range_sum(l, r) == sum(a[l:r])
        elif n:
            i = random.randrange(n)
            assert bit.get(i) == a[i]

# lower_bound（非負のみ）
for _ in range(400):
    n = random.randint(0, 20)
    a = [random.randint(0, 3) for _ in range(n)]
    bit = m.FenwickTree(n, a)
    for _ in range(30):
        if n and random.random() < 0.5:
            i = random.randrange(n)
            x = random.randint(-a[i], 3)
            a[i] += x
            bit.add(i, x)
        w = random.randint(-2, sum(a) + 3)
        exp = n + 1
        for i in range(n + 1):
            if sum(a[:i]) >= w:
                exp = i
                break
        assert bit.lower_bound(w) == exp, (a, w)

# RangeAddFenwickTree
for _ in range(400):
    n = random.randint(0, 20)
    a = [0] * n
    bit = m.RangeAddFenwickTree(n)
    for _ in range(40):
        l = random.randint(0, n)
        r = random.randint(l, n)
        t = random.randrange(3)
        if t == 0:
            x = random.randint(-9, 9)
            for i in range(l, r):
                a[i] += x
            bit.add(l, r, x)
        elif t == 1:
            assert bit.sum(r) == sum(a[:r])
        else:
            assert bit.range_sum(l, r) == sum(a[l:r])

# 転倒数
for _ in range(500):
    n = random.randint(0, 15)
    a = [random.randint(-5, 5) for _ in range(n)]
    exp = sum(a[i] > a[j] for i in range(n) for j in range(i + 1, n))
    assert m.inversion_number(a) == exp
assert m.inversion_number(["b", "a", "c", "a"]) == 3
print("ok")
