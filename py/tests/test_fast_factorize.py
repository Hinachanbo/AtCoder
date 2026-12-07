import random
from _load import load

m = load("math/fast_factorize")
random.seed(3)


def naive_factorize(n):
    res = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            res.append(d)
            n //= d
        d += 1
    if n > 1:
        res.append(n)
    return res


for n in range(0, 2000):
    f = naive_factorize(n) if n >= 1 else []
    assert m.is_prime(n) == (n >= 2 and f == [n]), n
    if n >= 1:
        assert m.factorize(n) == f, n
        assert m.divisors(n) == [d for d in range(1, n + 1) if n % d == 0]
for _ in range(60):
    n = random.randint(1, 10**10)
    f = naive_factorize(n)
    assert m.factorize(n) == f
    assert m.is_prime(n) == (f == [n])

primes = [2, 3, 5, 7, 61, 1009, 10007, 10**9 + 7, 998244353, 10**9 + 9, 999999999989,
          (1 << 61) - 1, 999999999999999989, 4611686018427387847, 18446744073709551557]
for p in primes:
    assert m.is_prime(p), p
# 強擬素数・カーマイケル数
for c in (561, 1105, 1729, 2047, 3215031751, 3825123056546413051, 318665857834031151167461 % (1 << 64) | 1,
          4759123141 * 3, 341550071728321):
    if c in (318665857834031151167461 % (1 << 64) | 1,):
        continue
    assert not m.is_prime(c), c

small = [p for p in range(2, 200) if m.is_prime(p)]
mid = [1009, 10007, 1000003, 10**9 + 7, 998244353, 10**9 + 9]
for _ in range(300):
    fs = []
    x = 1
    while True:
        p = random.choice(random.choice([small, mid, primes]))
        if x * p >= 1 << 64:
            break
        x *= p
        fs.append(p)
        if random.random() < 0.3:
            break
    if not fs:
        continue
    assert m.factorize(x) == sorted(fs), x
    pairs = m.factorize_pairs(x)
    y = 1
    for p, e in pairs:
        y *= p ** e
    assert y == x and [p for p, _ in pairs] == sorted(set(fs))
# 素数の2乗・半素数（rho の苦手ケース）
for a, b in ((10**9 + 7, 10**9 + 7), (10**9 + 7, 10**9 + 9), (998244353, 998244353),
             (4294967291, 4294967279), (3, 3), (5, 5), (999983, 999983), (2147483647, 2147483647)):
    assert m.factorize(a * b) == sorted([a, b])
assert m.factorize(1) == [] and m.divisors(1) == [1] and m.factorize_pairs(1) == []
ds = m.divisors(10**18)
assert len(ds) == 19 * 19 and ds == sorted(ds) and all(10**18 % d == 0 for d in ds)
print("ok")
