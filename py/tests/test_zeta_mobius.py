import random
from math import gcd
from _load import load

m = load("math/zeta_mobius")
random.seed(6)

for _ in range(200):
    n = random.randrange(0, 7)
    size = 1 << n
    mod = random.choice([None, 998244353, 7])
    hi = 10 if mod is None else mod
    f = [random.randrange(-hi, hi) for _ in range(size)]
    red = (lambda x: x) if mod is None else (lambda x: x % mod)

    g = m.subset_zeta(f[:], mod)
    assert g == [red(sum(f[t] for t in range(size) if t & s == t)) for s in range(size)]
    assert m.subset_mobius(g[:], mod) == [red(x) for x in f]

    g = m.superset_zeta(f[:], mod)
    assert g == [red(sum(f[t] for t in range(size) if t & s == s)) for s in range(size)]
    assert m.superset_mobius(g[:], mod) == [red(x) for x in f]

    # その場で書き換えて同じ配列を返す
    h = f[:]
    assert m.subset_zeta(h, mod) is h

for _ in range(300):
    N = random.randrange(0, 40)
    mod = random.choice([None, 998244353, 7])
    hi = 10 if mod is None else mod
    f = [random.randrange(-hi, hi) for _ in range(N + 1)]
    red = (lambda x: x) if mod is None else (lambda x: x % mod)

    g = m.divisor_zeta(f[:], mod)
    assert g[0] == f[0]
    assert g[1:] == [red(sum(f[d] for d in range(1, n + 1) if n % d == 0)) for n in range(1, N + 1)]
    assert m.divisor_mobius(g[:], mod)[1:] == [red(x) for x in f[1:]]

    g = m.multiple_zeta(f[:], mod)
    assert g[0] == f[0]
    assert g[1:] == [red(sum(f[k] for k in range(n, N + 1, n))) for n in range(1, N + 1)]
    assert m.multiple_mobius(g[:], mod)[1:] == [red(x) for x in f[1:]]

    a = [random.randrange(-hi, hi) for _ in range(N + 1)]
    b = [random.randrange(-hi, hi) for _ in range(N + 1)]
    eg = [0] * (N + 1)
    el = [0] * (N + 1)
    for i in range(1, N + 1):
        for j in range(1, N + 1):
            eg[gcd(i, j)] += a[i] * b[j]
            l = i * j // gcd(i, j)
            if l <= N:
                el[l] += a[i] * b[j]
    a0, b0 = a[:], b[:]
    assert m.gcd_convolution(a, b, mod) == [red(x) for x in eg]
    assert m.lcm_convolution(a, b, mod) == [red(x) for x in el]
    assert a == a0 and b == b0

# 素数列挙
for n in range(0, 200):
    assert m._primes(n) == [p for p in range(2, n + 1) if all(p % q for q in range(2, p))]
print("ok")
