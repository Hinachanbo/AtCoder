import random
from math import gcd
from _load import load

m = load("math/mod_arith")
random.seed(5)


def naive_dlog(x, y, mod):
    cur = 1 % mod
    for k in range(mod + 2):
        if cur == y % mod:
            return k
        cur = cur * x % mod
    return -1


for mod in range(1, 45):
    for x in range(0, mod + 1):
        for y in range(0, mod + 1):
            assert m.discrete_log(x, y, mod) == naive_dlog(x, y, mod), (x, y, mod)
for _ in range(400):
    mod = random.randint(1, 3000)
    x = random.randint(0, 5000)
    y = random.randint(0, 5000)
    assert m.discrete_log(x, y, mod) == naive_dlog(x, y, mod), (x, y, mod)
for _ in range(30):
    mod = random.choice([10**9 + 7, 998244353, 10**9, 2**30, 999999999, 6 * 10**8])
    x = random.randint(0, mod - 1)
    k = random.randint(0, mod)
    y = pow(x, k, mod)
    r = m.discrete_log(x, y, mod)
    assert 0 <= r <= k and pow(x, r, mod) == y

primes = [p for p in range(2, 250) if all(p % d for d in range(2, p))]
for p in primes:
    sq = {}
    for r in range(p):
        sq.setdefault(r * r % p, r)
    for a in range(-3, p + 3):
        r = m.mod_sqrt(a, p)
        if a % p in sq:
            assert 0 <= r < p and r * r % p == a % p, (a, p)
        else:
            assert r == -1
for p in (998244353, 10**9 + 7, 10**9 + 9, 469762049, (1 << 61) - 1, 999999999989):
    for _ in range(100):
        a = random.randint(0, p - 1)
        r = m.mod_sqrt(a, p)
        if pow(a, (p - 1) // 2, p) == p - 1:
            assert r == -1
        else:
            assert 0 <= r < p and r * r % p == a
        b = a * a % p
        r = m.mod_sqrt(b, p)
        assert r in (a, p - a) or (a == 0 and r == 0)


def naive_order(a, mod):
    if mod == 1:
        return 1
    if gcd(a, mod) != 1:
        return -1
    cur = a % mod
    k = 1
    while cur != 1:
        cur = cur * a % mod
        k += 1
    return k


for p in primes:
    g = m.primitive_root(p)
    exp = next(h for h in range(1, p) if naive_order(h, p) == p - 1)
    assert g == exp, (p, g, exp)
assert m.primitive_root(998244353) == 3
assert m.primitive_root(10**9 + 7) == 5
assert m.primitive_root(469762049) == 3
assert m.primitive_root(167772161) == 3

for mod in range(1, 120):
    for a in range(-2, mod + 2):
        assert m.mod_order(a, mod) == naive_order(a, mod), (a, mod)
assert m.mod_order(3, 998244353) == 998244352
print("ok")
