import random
from math import comb, factorial
from _load import load

m = load("math/combination")
random.seed(1)

for mod in (998244353, 10**9 + 7, 101, 13):
    N = min(300, mod - 1)
    c = m.Combination(N, mod)
    for n in range(0, N + 1, max(1, N // 40)):
        for k in range(-2, n + 3):
            exp = comb(n, k) % mod if 0 <= k <= n else 0
            assert c.comb(n, k) == exp
            expp = factorial(n) // factorial(n - k) % mod if 0 <= k <= n else 0
            assert c.perm(n, k) == expp
    for i in range(1, N + 1):
        assert c.inv(i) * i % mod == 1
        assert c.fact[i] == factorial(i) % mod
        assert c.fact[i] * c.ifact[i] % mod == 1
    for n in range(0, N // 2):
        for k in range(0, N // 2):
            if n + k - 1 > N:
                continue
            exp = (comb(n + k - 1, k) if n > 0 else int(k == 0)) % mod
            assert c.homo(n, k) == exp
    for n in range(0, N // 2):
        assert c.catalan(n) == comb(2 * n, n) // (n + 1) % mod
    for _ in range(200):
        ks = [random.randint(0, 5) for _ in range(random.randint(0, 5))]
        if sum(ks) > N:
            continue
        exp = factorial(sum(ks))
        for k in ks:
            exp //= factorial(k)
        assert c.multinomial(ks) == exp % mod

# extend
c = m.Combination(5)
c.extend(3)
c.extend(50)
c.extend(100)
for n in range(101):
    assert c.fact[n] == factorial(n) % m.MOD
    assert c.fact[n] * c.ifact[n] % m.MOD == 1
assert m.Combination(0).comb(0, 0) == 1

for _ in range(500):
    n = random.randint(0, 10**18)
    k = random.randint(-1, 30)
    mod = random.choice([998244353, 10**9 + 7, 1009])
    exp = comb(n, k) % mod if 0 <= k <= n else 0
    assert m.comb_large_n(n, k, mod) == exp
for n in range(0, 40):
    for k in range(-1, n + 2):
        assert m.comb_large_n(n, k, 998244353) == (comb(n, k) if 0 <= k <= n else 0) % 998244353

for mod in (None, 6, 1000):
    t = m.pascal_table(30, mod)
    for i in range(31):
        for j in range(31):
            exp = comb(i, j)
            assert t[i][j] == (exp if mod is None else exp % mod)
print("ok")
