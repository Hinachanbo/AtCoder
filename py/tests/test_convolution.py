import random
from _load import load

m = load("math/convolution")
random.seed(1)
MOD = m.MOD


def naive(a, b, mod=None):
    if not a or not b:
        return []
    res = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            res[i + j] += x * y
    return res if mod is None else [x % mod for x in res]


# butterfly の往復
for h in range(0, 8):
    n = 1 << h
    a = [random.randrange(MOD) for _ in range(n)]
    b = a[:]
    m.butterfly(b)
    m.butterfly_inv(b)
    inv = pow(n, MOD - 2, MOD)
    assert [x * inv % MOD for x in b] == a

for _ in range(60):
    n = random.choice([0, 1, 2, 5, 30, 41, 60, 100, 150])
    k = random.choice([0, 1, 3, 40, 41, 64, 97, 130])
    lo, hi = random.choice([(0, MOD), (-10**9, 10**9), (0, 2), (MOD - 2, MOD + 5)])
    a = [random.randrange(lo, hi) for _ in range(n)]
    b = [random.randrange(lo, hi) for _ in range(k)]
    assert m.convolution(a, b) == naive(a, b, MOD)
    for mod in (10**9 + 7, 998244353, 2, 1000003, (1 << 31) - 1):
        assert m.convolution_mod(a, b, mod) == naive(a, b, mod)

a = [random.randrange(MOD) for _ in range(77)]
assert m.convolution(a, a) == naive(a, a, MOD)

for _ in range(100):
    n = random.choice([1, 20, 50, 120])
    k = random.choice([1, 45, 100])
    B = random.choice([10, 10**6, 10**9, 10**11])
    a = [random.randrange(-B, B + 1) for _ in range(n)]
    b = [random.randrange(-B, B + 1) for _ in range(k)]
    assert m.convolution_ll(a, b) == naive(a, b)

# 大きめ
n = 1500
a = [random.randrange(MOD) for _ in range(n)]
b = [random.randrange(MOD) for _ in range(n)]
c = m.convolution(a, b)
for k in random.sample(range(2 * n - 1), 20):
    assert c[k] == sum(a[i] * b[k - i] for i in range(max(0, k - n + 1), min(n, k + 1))) % MOD
print("ok")
