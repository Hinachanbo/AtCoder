import random
from _load import load

m = load("math/fps")
random.seed(2)
MOD = m.MOD


def naive_mul(a, b, deg):
    res = [0] * deg
    for i, x in enumerate(a):
        if i >= deg:
            break
        for j, y in enumerate(b):
            if i + j >= deg:
                break
            res[i + j] = (res[i + j] + x * y) % MOD
    return res


def naive_inv(f, deg):
    g = [0] * deg
    i0 = pow(f[0], MOD - 2, MOD)
    g[0] = i0
    for i in range(1, deg):
        s = 0
        for j in range(1, min(i, len(f) - 1) + 1):
            s += f[j] * g[i - j]
        g[i] = -s * i0 % MOD
    return g


def naive_exp(f, deg):
    # g' = f' g
    g = [0] * deg
    g[0] = 1
    for i in range(1, deg):
        s = 0
        for j in range(1, min(i, len(f) - 1) + 1):
            s += j * f[j] * g[i - j]
        g[i] = s % MOD * pow(i, MOD - 2, MOD) % MOD
    return g


def naive_log(f, deg):
    # f' = g' f
    g = [0] * deg
    ff = f + [0] * deg
    for i in range(1, deg):
        s = i * ff[i]
        for j in range(1, i):
            s -= j * g[j] * ff[i - j]
        g[i] = s % MOD * pow(i, MOD - 2, MOD) % MOD
    return g


def rnd(n, small=False):
    if small:
        return [random.randrange(3) for _ in range(n)]
    return [random.randrange(MOD) for _ in range(n)]


for it in range(30):
    n = random.choice([1, 2, 3, 7, 16, 33, 64, 100, 150])
    deg = random.choice([1, 2, 5, 31, 32, 90, 129, 200])
    f = rnd(n)
    g = rnd(random.choice([1, 4, 50, 120]))
    assert m.convolution(f, g) == naive_mul(f, g, len(f) + len(g) - 1)
    assert m.fps_mul(f, g, deg) == naive_mul(f, g, deg)
    s = m.fps_add(f, g)
    d = m.fps_sub(f, g)
    L = max(len(f), len(g))
    ff = f + [0] * (L - len(f))
    gg = g + [0] * (L - len(g))
    assert s == [(x + y) % MOD for x, y in zip(ff, gg)]
    assert d == [(x - y) % MOD for x, y in zip(ff, gg)]

    # inv
    f1 = f[:]
    f1[0] = random.randrange(1, MOD)
    assert m.fps_inv(f1, deg) == naive_inv(f1, deg)
    assert m.fps_inv(f1) == naive_inv(f1, len(f1))
    assert m.fps_div(g, f1, deg) == naive_mul(g, naive_inv(f1, deg), deg)

    # diff / integral
    assert m.fps_diff(m.fps_integral(f)) == f
    assert m.fps_integral(f)[0] == 0

    # log / exp
    f2 = f[:]
    f2[0] = 1
    assert m.fps_log(f2, deg) == naive_log(f2, deg)
    f3 = f[:]
    f3[0] = 0
    assert m.fps_exp(f3, deg) == naive_exp(f3, deg)
    assert m.fps_log(m.fps_exp(f3, deg), deg) == (f3 + [0] * deg)[:deg]

    # eval
    x = random.randrange(MOD)
    assert m.fps_eval(f, x) == sum(c * pow(x, i, MOD) for i, c in enumerate(f)) % MOD

# pow
for it in range(120):
    n = random.choice([1, 2, 5, 12, 40])
    deg = random.choice([1, 2, 7, 30, 64])
    f = rnd(n, small=random.random() < 0.5)
    for z in range(random.choice([0, 0, 1, 2, 5])):
        if z < n:
            f[z] = 0
    k = random.choice([0, 1, 2, 3, 5, 10, 31])
    exp = [1] + [0] * (deg - 1)
    for _ in range(k):
        exp = naive_mul(exp, f, deg)
    assert m.fps_pow(f, k, deg) == exp, (f, k, deg)
# 巨大な指数
f = [1, 1]
k = 10**18
r = m.fps_pow(f, k, 4)
assert r == [1, k % MOD, k * (k - 1) // 2 % MOD, k * (k - 1) * (k - 2) // 6 % MOD]
assert m.fps_pow([0, 1], 10**18, 5) == [0] * 5
assert m.fps_pow([2], 10**18, 3) == [pow(2, 10**18, MOD), 0, 0]

# sqrt
cnt_none = 0
for it in range(120):
    n = random.choice([1, 2, 5, 12, 40])
    deg = random.choice([1, 2, 7, 30, 64])
    if random.random() < 0.6:
        g = rnd(n)
        for z in range(random.choice([0, 0, 1, 2])):
            if z < n:
                g[z] = 0
        f = naive_mul(g, g, deg)
        r = m.fps_sqrt(f, deg)
        assert r is not None and len(r) == deg
        assert naive_mul(r, r, deg) == f
    else:
        f = rnd(n)
        r = m.fps_sqrt(f, deg)
        ff = (f + [0] * deg)[:deg]
        if r is None:
            cnt_none += 1
            # 先頭の非零項が奇数次か、非平方剰余
            lead = next(i for i in range(deg) if ff[i])
            assert lead % 2 == 1 or pow(ff[lead], (MOD - 1) // 2, MOD) != 1
        else:
            assert naive_mul(r, r, deg) == ff
assert cnt_none > 0

# divmod
for it in range(120):
    f = rnd(random.choice([0, 1, 3, 10, 60, 130]))
    g = rnd(random.choice([1, 2, 5, 50, 100]))
    if random.random() < 0.3:
        g += [0, 0]
        f += [0]
    if all(x == 0 for x in g):
        g[0] = 1
    q, r = m.poly_divmod(f, g)
    gt = g[:]
    while gt[-1] == 0:
        gt.pop()
    assert len(r) < len(gt)
    assert not q or q[-1] != 0
    assert not r or r[-1] != 0
    L = max(len(f), len(q) + len(gt)) + 1
    qg = naive_mul(q, gt, L)
    for i in range(L):
        assert (qg[i] + (r[i] if i < len(r) else 0)) % MOD == (f[i] if i < len(f) else 0)

# taylor shift
for it in range(100):
    f = rnd(random.choice([1, 2, 9, 50, 90]))
    c = random.choice([0, 1, MOD - 1, random.randrange(MOD)])
    g = m.taylor_shift(f, c)
    for _ in range(3):
        x = random.randrange(MOD)
        assert m.fps_eval(g, x) == m.fps_eval(f, (x + c) % MOD)

# 大きめ
n = 600
f = rnd(n)
f[0] = 1
g = m.fps_inv(f)
assert naive_mul(f, g, 50) == [1] + [0] * 49
fg = m.fps_mul(f, g, n)
assert fg == [1] + [0] * (n - 1)
h = f[:]
h[0] = 0
assert m.fps_log(m.fps_exp(h)) == h
print("ok")


def test_large_identities():
    # 大きめサイズ（2冪でない長さを含む）での恒等式チェック
    rnd = random.Random(2024)
    for n in (1, 2, 3, 5, 100, 1000, 1025, 2049):
        f = [rnd.randrange(MOD) for _ in range(n)]
        f[0] = 1
        # exp(log f) = f, log(exp g) = g
        assert m.fps_exp(m.fps_log(f)) == f
        g = f[:]
        g[0] = 0
        assert m.fps_log(m.fps_exp(g)) == g
        # f * (1/f) = 1
        assert m.fps_mul(f, m.fps_inv(f)) == [1] + [0] * (n - 1)
        # sqrt(f^2) ^2 = f^2
        f2 = m.fps_mul(f, f)
        s = m.fps_sqrt(f2)
        assert s is not None and m.fps_mul(s, s) == f2
        assert s == f or s == [(-x) % MOD for x in f]
        # pow(f, 3) = f * f * f
        assert m.fps_pow(f, 3) == m.fps_mul(f2, f)
        # deg を len(f) より長く / 短く指定
        d = n + 7
        e = m.fps_exp(g, d)
        assert m.fps_log(e) == g + [0] * 7
        assert m.fps_exp(g, max(1, n // 2)) == e[:max(1, n // 2)]
        s2 = m.fps_sqrt(f, d)
        assert m.fps_mul(s2, s2) == f + [0] * 7


test_large_identities()
print("ok (large identities)")
