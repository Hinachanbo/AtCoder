import random

from _load import load

m = load("ds/lazy_segtree")
random.seed(5)
INF = 10 ** 18
MOD = 998244353

# 例1: 区間加算・区間最小 ＋ max_right / min_left
for _ in range(300):
    n = random.randint(0, 20)
    a = [random.randint(-20, 20) for _ in range(n)]
    seg = m.LazySegTree(min, INF, lambda f, x: f + x, lambda f, g: f + g, 0, a)
    for _ in range(50):
        t = random.randrange(8)
        l = random.randint(0, n)
        r = random.randint(l, n)
        if t == 0:
            x = random.randint(-9, 9)
            for i in range(l, r):
                a[i] += x
            seg.apply(l, r, x)
        elif t == 1:
            assert seg.prod(l, r) == min(a[l:r], default=INF)
        elif t == 2 and n:
            p = random.randrange(n)
            a[p] = random.randint(-20, 20)
            seg.set(p, a[p])
        elif t == 3 and n:
            p = random.randrange(n)
            assert seg.get(p) == a[p]
        elif t == 4 and n:
            p = random.randrange(n)
            x = random.randint(-9, 9)
            a[p] += x
            seg.apply_point(p, x)
        elif t == 5:
            assert seg.all_prod() == min(a, default=INF)
        elif t == 6:
            y = random.randint(-25, 25)
            exp = l
            while exp < n and a[exp] >= y:
                exp += 1
            assert seg.max_right(l, lambda s: s >= y) == exp
        else:
            y = random.randint(-25, 25)
            exp = r
            while exp > 0 and a[exp - 1] >= y:
                exp -= 1
            assert seg.min_left(r, lambda s: s >= y) == exp

# 例2: 区間加算・区間和（和 << 32 | 長さ）
MASK = (1 << 32) - 1
for _ in range(300):
    n = random.randint(0, 20)
    a = [random.randint(0, 20) for _ in range(n)]
    seg = m.LazySegTree(
        lambda x, y: x + y, 0,
        lambda f, x: x + ((f * (x & MASK)) << 32),
        lambda f, g: f + g, 0,
        [(v << 32) | 1 for v in a],
    )
    for _ in range(50):
        l = random.randint(0, n)
        r = random.randint(l, n)
        if random.random() < 0.5:
            x = random.randint(0, 9)
            for i in range(l, r):
                a[i] += x
            seg.apply(l, r, x)
        else:
            assert seg.prod(l, r) >> 32 == sum(a[l:r])
            # 和 <= x となる最大の r
            x = random.randint(0, 100)
            exp = l
            while exp < n and sum(a[l:exp + 1]) <= x:
                exp += 1
            assert seg.max_right(l, lambda s: (s >> 32) <= x) == exp
            exp = r
            while exp > 0 and sum(a[exp - 1:r]) <= x:
                exp -= 1
            assert seg.min_left(r, lambda s: (s >> 32) <= x) == exp

# 例3: 区間代入・区間最小
for _ in range(300):
    n = random.randint(0, 20)
    a = [random.randint(-20, 20) for _ in range(n)]
    seg = m.LazySegTree(
        min, INF,
        lambda f, x: x if f is None else f,
        lambda f, g: g if f is None else f,
        None, a,
    )
    for _ in range(50):
        l = random.randint(0, n)
        r = random.randint(l, n)
        if random.random() < 0.5:
            x = random.randint(-20, 20)
            for i in range(l, r):
                a[i] = x
            seg.apply(l, r, x)
        else:
            assert seg.prod(l, r) == min(a[l:r], default=INF)

# 非可換な作用: 区間アフィン変換・区間和（値 = (和, 長さ)、作用 = (b, c): x -> bx + c）
for _ in range(300):
    n = random.randint(0, 20)
    a = [random.randint(0, 20) for _ in range(n)]
    seg = m.LazySegTree(
        lambda x, y: ((x[0] + y[0]) % MOD, x[1] + y[1]), (0, 0),
        lambda f, x: ((f[0] * x[0] + f[1] * x[1]) % MOD, x[1]),
        lambda f, g: (f[0] * g[0] % MOD, (f[0] * g[1] + f[1]) % MOD), (1, 0),
        [(v, 1) for v in a],
    )
    for _ in range(50):
        l = random.randint(0, n)
        r = random.randint(l, n)
        if random.random() < 0.5:
            b = random.randint(0, 5)
            c = random.randint(0, 5)
            for i in range(l, r):
                a[i] = (a[i] * b + c) % MOD
            seg.apply(l, r, (b, c))
        else:
            assert seg.prod(l, r)[0] == sum(a[l:r]) % MOD

# 特化版: 区間加算・区間最小 / 最大
for it in range(600):
    n = random.randint(0, 20)
    is_max = it % 2 == 1
    a = [random.randint(-20, 20) for _ in range(n)]
    seg = m.RangeAddRangeMin(list(a), is_max=is_max) if it % 3 else None
    if seg is None:
        a = [0] * n
        seg = m.RangeAddRangeMin(n, is_max=is_max)
    f = max if is_max else min
    e = -seg.INF if is_max else seg.INF
    for _ in range(50):
        t = random.randrange(5)
        l = random.randint(0, n)
        r = random.randint(l, n)
        if t == 0:
            x = random.randint(-20, 20)
            for i in range(l, r):
                a[i] += x
            seg.apply(l, r, x)
        elif t == 1:
            assert seg.prod(l, r) == f(a[l:r], default=e)
        elif t == 2 and n:
            p_ = random.randrange(n)
            assert seg.get(p_) == a[p_]
        elif t == 3 and n:
            p_ = random.randrange(n)
            a[p_] = random.randint(-20, 20)
            seg.set(p_, a[p_])
        else:
            assert seg.all_prod() == f(a, default=e)

# 特化版: 区間アフィン・区間和
for it in range(600):
    n = random.randint(0, 20)
    mod = MOD if it % 2 else random.choice([1, 2, 7, 10**9 + 7])
    a = [random.randint(0, 20) % mod for _ in range(n)]
    if it % 3:
        seg = m.RangeAffineRangeSum(list(a), mod)
    else:
        a = [0] * n
        seg = m.RangeAffineRangeSum(n, mod)
    for _ in range(50):
        t = random.randrange(5)
        l = random.randint(0, n)
        r = random.randint(l, n)
        if t == 0:
            b = random.randrange(mod) if random.random() < 0.7 else random.randrange(2) % mod
            c = random.randrange(mod)
            for i in range(l, r):
                a[i] = (a[i] * b + c) % mod
            seg.apply(l, r, b, c)
        elif t == 1:
            assert seg.prod(l, r) == sum(a[l:r]) % mod
        elif t == 2 and n:
            p_ = random.randrange(n)
            assert seg.get(p_) == a[p_]
        elif t == 3 and n:
            p_ = random.randrange(n)
            a[p_] = random.randrange(mod)
            seg.set(p_, a[p_])
        else:
            assert seg.all_prod() == sum(a) % mod
print("ok")
