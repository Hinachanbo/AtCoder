import random
from math import comb
from _load import load

m = load("math/arbitrary_mod_binomial")
random.seed(8)

# 小さい mod を全部
for mod in range(1, 61):
    amb = m.ArbitraryModBinomial(mod)
    for n in range(0, 45):
        for k in range(-1, n + 2):
            exp = comb(n, k) % mod if 0 <= k <= n else 0
            assert amb.comb(n, k) == exp, (n, k, mod)
    for _ in range(40):
        n = random.randint(0, 10**18)
        k = random.randint(0, n)
        if random.random() < 0.5:
            k = random.choice([random.randint(0, min(n, 40)), n - random.randint(0, min(n, 40))])
        if min(k, n - k) > 40:
            continue
        assert amb.comb(n, k) == comb(n, k) % mod, (n, k, mod)

for mod in (2**10, 3**7, 5**5, 7**4, 1009, 10007, 2**4 * 3**3 * 5**2, 999983, 10**6, 720720, 2**16, 9973 * 97):
    amb = m.ArbitraryModBinomial(mod)
    for _ in range(150):
        n = random.randint(0, 3000)
        k = random.randint(-1, n + 1)
        exp = comb(n, k) % mod if 0 <= k <= n else 0
        assert amb.comb(n, k) == exp, (n, k, mod)
    for _ in range(100):
        n = random.randint(0, 10**18)
        k = random.randint(0, min(n, 50))
        if random.random() < 0.5:
            k = n - k
        assert amb.comb(n, k) == comb(n, min(k, n - k)) % mod, (n, k, mod)

for p, q in ((2, 1), (2, 2), (2, 3), (2, 5), (3, 1), (3, 3), (5, 2), (7, 1), (11, 2), (13, 1)):
    ppb = m.PrimePowerBinomial(p, q)
    for n in range(0, 120):
        for k in range(-1, n + 2):
            exp = comb(n, k) % p ** q if 0 <= k <= n else 0
            assert ppb.comb(n, k) == exp, (n, k, p, q)

for p in (2, 3, 5, 7, 11, 13, 101):
    for n in range(0, 90):
        for k in range(-1, n + 2):
            exp = comb(n, k) % p if 0 <= k <= n else 0
            assert m.lucas(n, k, p) == exp
    for _ in range(100):
        n = random.randint(0, 10**18)
        k = random.randint(0, 50)
        if k <= n:
            assert m.lucas(n, k, p) == comb(n, k) % p
            assert m.lucas(n, n - k, p) == comb(n, k) % p
print("ok")
