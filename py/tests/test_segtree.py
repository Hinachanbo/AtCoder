import random
from math import gcd

from _load import load

m = load("ds/segtree")
random.seed(4)
INF = 10 ** 18
MOD = 998244353


def fold(op, e, xs):
    r = e
    for x in xs:
        r = op(r, x)
    return r


# 非可換（一次関数の合成 (a, b): x -> ax + b）
def comp(f, g):
    return (f[0] * g[0] % MOD, (g[0] * f[1] + g[1]) % MOD)


cases = [
    (min, INF, lambda: random.randint(-50, 50)),
    (max, -INF, lambda: random.randint(-50, 50)),
    (lambda a, b: a + b, 0, lambda: random.randint(-50, 50)),
    (gcd, 0, lambda: random.randint(0, 60)),
    (comp, (1, 0), lambda: (random.randint(1, 9), random.randint(0, 9))),
]

for _ in range(300):
    op, e, gen = random.choice(cases)
    n = random.randint(0, 20)
    if random.random() < 0.5:
        a = [gen() for _ in range(n)]
        seg = m.SegTree(op, e, a)
    else:
        a = [e] * n
        seg = m.SegTree(op, e, n)
    for _ in range(40):
        t = random.randrange(4)
        if t == 0 and n:
            p = random.randrange(n)
            x = gen()
            a[p] = x
            seg.set(p, x)
        elif t == 1 and n:
            p = random.randrange(n)
            assert seg.get(p) == a[p]
        elif t == 2:
            l = random.randint(0, n)
            r = random.randint(l, n)
            assert seg.prod(l, r) == fold(op, e, a[l:r])
        else:
            assert seg.all_prod() == fold(op, e, a)

# max_right / min_left（非負の和で「和 <= x」、min で「min >= x」）
for _ in range(600):
    n = random.randint(0, 20)
    a = [random.randint(0, 5) for _ in range(n)]
    seg = m.SegTree(lambda x, y: x + y, 0, a)
    seg2 = m.SegTree(min, INF, a)
    for _ in range(20):
        if n and random.random() < 0.3:
            p = random.randrange(n)
            a[p] = random.randint(0, 5)
            seg.set(p, a[p])
            seg2.set(p, a[p])
        x = random.randint(0, 20)
        l = random.randint(0, n)
        exp = l
        while exp < n and sum(a[l:exp + 1]) <= x:
            exp += 1
        assert seg.max_right(l, lambda s: s <= x) == exp
        r = random.randint(0, n)
        exp = r
        while exp > 0 and sum(a[exp - 1:r]) <= x:
            exp -= 1
        assert seg.min_left(r, lambda s: s <= x) == exp

        y = random.randint(0, 5)
        exp = l
        while exp < n and a[exp] >= y:
            exp += 1
        assert seg2.max_right(l, lambda s: s >= y) == exp
        exp = r
        while exp > 0 and a[exp - 1] >= y:
            exp -= 1
        assert seg2.min_left(r, lambda s: s >= y) == exp
print("ok")
