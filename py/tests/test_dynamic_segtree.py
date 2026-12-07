import random
from _load import load

m = load("ds/dynamic_segtree")
random.seed(1)

for case in range(300):
    n = random.choice([1, 2, 3, 7, 8, 30, 10**18])
    hi = min(n, 40) if random.random() < 0.7 else n
    kind = random.randrange(2)
    if kind == 0:
        op, e = (lambda a, b: a + b), 0
    else:
        # 非可換: 文字列連結
        op, e = (lambda a, b: a + b), ""
    seg = m.DynamicSegTree(op, e, n)
    d = {}
    pts = [random.randrange(hi) for _ in range(8)] + [n - 1, 0]

    def naive(l, r):
        res = e
        for p in sorted(d):
            if l <= p < r:
                res = op(res, d[p])
        return res

    for _ in range(60):
        t = random.randrange(5)
        if t == 0:
            p = random.choice(pts)
            x = random.randrange(1, 10) if kind == 0 else random.choice("abc")
            seg.set(p, x)
            d[p] = x
        elif t == 1:
            p = random.choice(pts + [random.randrange(n)])
            assert seg.get(p) == d.get(p, e)
        elif t == 2:
            l = random.choice(pts + [random.randrange(n)])
            r = random.choice(pts + [random.randrange(n + 1), n])
            if l > r:
                l, r = r, l
            assert seg.prod(l, r) == naive(l, r)
            assert seg.all_prod() == naive(0, n)
        elif kind == 0 and t == 3:
            l = random.choice(pts + [n])
            lim = random.randrange(0, 30)
            f = lambda v: v <= lim
            got = seg.max_right(l, f)
            # 愚直: 点を左から足していき、超えた点が答え
            s = 0
            exp = n
            for p in sorted(d):
                if p >= l:
                    s += d[p]
                    if s > lim:
                        exp = p
                        break
            assert got == exp, (got, exp)
        elif kind == 0 and t == 4:
            r = random.choice(pts + [n, 0])
            lim = random.randrange(0, 30)
            f = lambda v: v <= lim
            got = seg.min_left(r, f)
            s = 0
            exp = 0
            for p in sorted(d, reverse=True):
                if p < r:
                    s += d[p]
                    if s > lim:
                        exp = p + 1
                        break
            assert got == exp, (got, exp)
print("ok")
