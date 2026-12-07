import random
from math import gcd
from _load import load

m = load("math/prime")
random.seed(2)


def naive_is_prime(n):
    return n >= 2 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def naive_factorize(n):
    res = []
    d = 2
    while n > 1:
        if n % d == 0:
            e = 0
            while n % d == 0:
                n //= d
                e += 1
            res.append((d, e))
        d += 1
    return res


N = 1200
naive_p = [i for i in range(N + 1) if naive_is_prime(i)]
for n in list(range(0, 60)) + [N]:
    assert m.primes_upto(n) == [p for p in naive_p if p <= n]
    t = m.is_prime_table(n)
    assert len(t) == n + 1
    assert [i for i in range(n + 1) if t[i]] == [p for p in naive_p if p <= n]

spf = m.spf_table(N)
phi = m.euler_phi_table(N)
mu = m.mobius_table(N)
assert mu[0] == 0
for x in range(1, N + 1):
    pf = naive_factorize(x)
    assert m.factorize_spf(x, spf) == pf
    assert m.factorize(x) == pf
    assert m.is_prime(x) == naive_is_prime(x)
    ds = [d for d in range(1, x + 1) if x % d == 0]
    assert m.divisors(x) == ds
    assert sorted(m.divisors_spf(x, spf)) == ds
    assert sorted(m.divisors_from_factors(pf)) == ds
    ph = sum(1 for i in range(1, x + 1) if gcd(i, x) == 1)
    assert m.euler_phi(x) == ph and phi[x] == ph
    exp_mu = 0 if any(e > 1 for _, e in pf) else (-1) ** len(pf)
    assert mu[x] == exp_mu
    if x >= 2:
        assert spf[x] == pf[0][0]
assert m.is_prime(0) is False and m.is_prime(1) is False
for n in range(0, 3):
    m.spf_table(n), m.euler_phi_table(n), m.mobius_table(n)

# 大きめの値
for _ in range(40):
    x = random.randint(1, 10**9)
    pf = m.factorize(x)
    y = 1
    for p, e in pf:
        assert m.is_prime(p)
        y *= p ** e
    assert y == x and pf == sorted(pf)
    ds = m.divisors(x)
    assert ds == sorted(set(ds)) and all(x % d == 0 for d in ds)
    cnt = 1
    for _, e in pf:
        cnt *= e + 1
    assert len(ds) == cnt
for p in (10**9 + 7, 998244353, 999999999989):
    assert m.is_prime(p) and m.factorize(p) == [(p, 1)]
assert m.euler_phi(10**9 + 7) == 10**9 + 6

# 区間篩
for _ in range(300):
    l = random.randint(0, 400)
    r = l + random.randint(0, 200)
    assert m.segment_sieve(l, r) == [p for p in naive_p if l <= p < r]
for _ in range(5):
    l = random.randint(10**9, 10**10)
    r = l + random.randint(0, 100)
    assert m.segment_sieve(l, r) == [x for x in range(l, r) if m.is_prime(x)]
print("ok")
