import random
from _load import load

m = load("math/poly_extra")
MOD = m.MOD
random.seed(2)


def mul(a, b):
    res = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            res[i + j] = (res[i + j] + x * y) % MOD
    return res


def ev(f, x):
    v = 0
    for c in reversed(f):
        v = (v * x + c) % MOD
    return v


def rnd(n):
    return [random.randrange(MOD) for _ in range(n)]


assert m.product_all([]) == [1]
for _ in range(60):
    k = random.randint(1, 12)
    polys = [rnd(random.randint(1, 30)) for _ in range(k)]
    ref = [1]
    for p in polys:
        ref = mul(ref, p)
    assert m.product_all(polys) == ref
# 1次式の総積（大きめ）
xs = rnd(700)
g = m.product_all([[1, x] for x in xs])
z = random.randrange(MOD)
v = 1
for x in xs:
    v = v * (1 + x * z) % MOD
assert ev(g, z) == v and len(g) == 701

for _ in range(200):
    n = random.choice([0, 1, 2, 5, 31, 33, 40, 70, 150])
    q = random.choice([0, 1, 2, 5, 31, 33, 40, 64, 65, 130])
    f = rnd(n)
    xs = [random.randrange(MOD) if random.random() < 0.9 else random.randrange(3) for _ in range(q)]
    assert m.multipoint_evaluation(f, xs) == [ev(f, x) for x in xs], (n, q)
f = rnd(600)
xs = rnd(500)
assert m.multipoint_evaluation(f, xs) == [ev(f, x) for x in xs]

for _ in range(150):
    n = random.choice([1, 2, 3, 5, 31, 32, 33, 40, 64, 65, 100])
    xs = random.sample(range(MOD), n) if random.random() < 0.7 else random.sample(range(2 * n), n)
    f = rnd(n)
    ys = [ev(f, x) for x in xs]
    assert m.interpolate(xs, ys) == f, n
assert m.interpolate([], []) == []
n = 400
xs = random.sample(range(MOD), n)
f = rnd(n)
assert m.interpolate(xs, [ev(f, x) for x in xs]) == f

# Σ a_i / (1 - b_i x)
for _ in range(100):
    n = random.choice([0, 1, 2, 10, 50, 120])
    deg = random.choice([0, 1, 5, 40, 100, 200])
    a = rnd(n)
    b = [random.randrange(MOD) if random.random() < 0.8 else random.randrange(2) for _ in range(n)]
    ref = []
    pw = [1] * n
    for k in range(deg):
        ref.append(sum(a[i] * pw[i] for i in range(n)) % MOD)
        pw = [pw[i] * b[i] % MOD for i in range(n)]
    assert m.sum_of_geometric(a, b, deg) == ref
    assert m.power_sums(b, deg) == [sum(pow(x, k, MOD) for x in b) % MOD for k in range(deg)]
# sum_of_rationals: P/Q を1点で検証
for _ in range(50):
    k = random.randint(1, 20)
    nums = [rnd(random.randint(1, 5)) for _ in range(k)]
    dens = [rnd(random.randint(1, 6)) for _ in range(k)]
    P, Q = m.sum_of_rationals(nums, dens)
    z = random.randrange(MOD)
    lhs = sum(ev(a, z) * pow(ev(b, z), MOD - 2, MOD) for a, b in zip(nums, dens)) % MOD
    assert ev(P, z) * pow(ev(Q, z), MOD - 2, MOD) % MOD == lhs
assert m.sum_of_rationals([], []) == ([0], [1])
# 大きめのサイズ（NTT・巡回畳み込み・転置版多点評価の経路）
for it in range(40):
    n = random.randint(33, 300)
    k = random.randint(33, 400)
    f = [random.randrange(MOD) for _ in range(k)]
    xs = [random.randrange(MOD) for _ in range(n)]
    if it % 4 == 0:
        xs[0] = 0
        f[-1] = 0
    assert m.multipoint_evaluation(f, xs) == [ev(f, x) for x in xs]
    xs = random.sample(range(MOD), n)
    ys = [random.randrange(MOD) for _ in range(n)]
    g = m.interpolate(xs, ys)
    assert len(g) == n and [ev(g, x) for x in xs] == ys
    b = [random.randrange(MOD) for _ in range(random.randint(1, 300))]
    a = [random.randrange(MOD) for _ in range(len(b))]
    deg = random.randint(1, 200)
    assert m.power_sums(b, deg) == [sum(pow(y, j, MOD) for y in b) % MOD for j in range(deg)]
    assert m.sum_of_geometric(a, b, deg) == [sum(x * pow(y, j, MOD) for x, y in zip(a, b)) % MOD for j in range(deg)]
    # 次数 2^k どうしの積（結果の長さが 2^k + 1）
    for d in (64, 128, 65, 100):
        p = [random.randrange(MOD) for _ in range(d + 1)]
        q = [random.randrange(MOD) for _ in range(d + 1)]
        if it < 3:
            assert m.convolution(p, q) == mul(p, q)
    polys = [[random.randrange(MOD), 1] for _ in range(n)]
    pr = m.product_all(polys)
    z = random.randrange(MOD)
    v = 1
    for p in polys:
        v = v * ev(p, z) % MOD
    assert len(pr) == n + 1 and ev(pr, z) == v
    kk = random.randint(50, 150)
    nums = [[random.randrange(MOD) for _ in range(random.randint(1, 3))] for _ in range(kk)]
    dens = [[random.randrange(MOD) for _ in range(random.randint(1, 3))] + [1] for _ in range(kk)]
    P, Q = m.sum_of_rationals(nums, dens)
    lhs = sum(ev(x, z) * pow(ev(y, z), MOD - 2, MOD) for x, y in zip(nums, dens)) % MOD
    assert ev(P, z) * pow(ev(Q, z), MOD - 2, MOD) % MOD == lhs
print("ok")
