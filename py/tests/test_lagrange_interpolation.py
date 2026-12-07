import random
from _load import load

m = load("math/lagrange_interpolation")
random.seed(8)


def ev(coef, x, mod):
    r = 0
    for c in reversed(coef):
        r = (r * x + c) % mod
    return r


for mod in (998244353, 10**9 + 7, 101, 13):
    for _ in range(300):
        n = random.randrange(1, min(12, mod))
        coef = [random.randrange(mod) for _ in range(n)]

        # 等差（0, 1, ..., n-1）
        y = [ev(coef, i, mod) for i in range(n)]
        for t in (0, n - 1, n, n + 1, random.randrange(mod), random.randrange(10**18), -random.randrange(100)):
            assert m.lagrange_eval_arith(y, t, mod) == ev(coef, t % mod, mod)

        # 等差（a + i*d）
        a = random.randrange(-50, 50)
        d = random.randrange(1, mod) if mod < 200 else random.choice([1, 2, 7, -3, 10**5])
        y = [ev(coef, (a + i * d) % mod, mod) for i in range(n)]
        for t in (a, a + d * (n - 1), a + 1, random.randrange(mod), random.randrange(10**18)):
            assert m.lagrange_eval_arith(y, t, mod, a, d) == ev(coef, t % mod, mod)

        # 一般の点
        xs = random.sample(range(mod), n)
        ys = [ev(coef, x, mod) for x in xs]
        for t in (xs[0], random.randrange(mod), random.randrange(10**18)):
            assert m.lagrange_eval(xs, ys, t, mod) == ev(coef, t % mod, mod)
        assert m.lagrange_polynomial(xs, ys, mod) == coef

assert m.lagrange_eval_arith([], 5) == 0
assert m.lagrange_polynomial([], []) == []

# Σ_{i=1..N} i^k
mod = 998244353
for k in range(0, 8):
    y = [0] * (k + 2)
    for i in range(1, k + 2):
        y[i] = (y[i - 1] + pow(i, k, mod)) % mod
    for N in (0, 5, 100, 12345):
        assert m.lagrange_eval_arith(y, N) == sum(pow(i, k, mod) for i in range(1, N + 1)) % mod
print("ok")
