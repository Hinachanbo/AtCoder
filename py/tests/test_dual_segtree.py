import random

from _load import load

m = load("ds/dual_segtree")
random.seed(11)
INF = 10 ** 18
M = 998244353

for _ in range(300):
    n = random.randint(1, 20)
    kind = random.randrange(5)
    if kind == 0:  # 区間加算（可換・伝搬なし）
        seg = m.DualSegTree(lambda f, g: f + g, 0, n, commutative=True)
        ident = 0
        gen = lambda: random.randint(-9, 9)
        act = lambda f, x: x + f
    elif kind == 1:  # 区間加算（伝搬あり）
        seg = m.DualSegTree(lambda f, g: f + g, 0, n)
        ident = 0
        gen = lambda: random.randint(-9, 9)
        act = lambda f, x: x + f
    elif kind == 2:  # 区間 chmin
        seg = m.DualSegTree(min, INF, n, commutative=random.random() < 0.5)
        ident = INF
        gen = lambda: random.randint(-9, 9)
        act = lambda f, x: min(f, x)
    elif kind == 3:  # 区間代入（非可換）
        seg = m.DualSegTree(lambda f, g: g if f is None else f, None, n)
        ident = None
        gen = lambda: random.randint(-9, 9)
        act = lambda f, x: f
    else:  # 一次関数の合成（非可換）
        seg = m.DualSegTree(
            lambda f, g: (f[0] * g[0] % M, (f[0] * g[1] + f[1]) % M), (1, 0), n)
        ident = (1, 0)
        gen = lambda: (random.randint(0, 9), random.randint(0, 9))
        act = None
    # 愚直: 各点に掛かった作用を古い順に持つ
    hist = [[] for _ in range(n)]

    def expect(p):
        if kind == 4:
            a, b = 1, 0
            for f in hist[p]:
                a, b = f[0] * a % M, (f[0] * b + f[1]) % M
            return (a, b)
        x = ident
        for f in hist[p]:
            x = act(f, x)
        return x

    for _ in range(50):
        t = random.randrange(5)
        if t <= 1:
            l = random.randint(0, n)
            r = random.randint(l, n)
            f = gen()
            seg.apply(l, r, f)
            for i in range(l, r):
                hist[i].append(f)
        elif t == 2:
            p = random.randrange(n)
            f = gen()
            seg.set(p, f)
            hist[p] = [f]
        else:
            p = random.randrange(n)
            assert seg.get(p) == expect(p), (kind, p)
print("ok")
