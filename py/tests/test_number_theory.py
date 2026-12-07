import random
from math import gcd
from _load import load

m = load("math/number_theory")
random.seed(4)

for _ in range(3000):
    hi = random.choice([10, 100, 10**18])
    a = random.randint(-hi, hi)
    b = random.randint(-hi, hi)
    g, x, y = m.ext_gcd(a, b)
    assert g == gcd(a, b) and a * x + b * y == g

for _ in range(3000):
    mod = random.randint(1, random.choice([30, 10**9, 10**18]))
    a = random.randint(-mod * 2, mod * 2)
    if gcd(a, mod) == 1:
        x = m.mod_inv(a, mod)
        assert 0 <= x < mod and (a * x - 1) % mod == 0
    else:
        try:
            m.mod_inv(a, mod)
            assert False
        except ValueError:
            pass

# crt: 小さい範囲は全探索と比較
for _ in range(3000):
    k = random.randint(0, 4)
    ms = [random.randint(1, 12) for _ in range(k)]
    rs = [random.randint(-20, 20) for _ in range(k)]
    L = 1
    for mm in ms:
        L = L * mm // gcd(L, mm)
    exp = (0, 0)
    for x in range(L):
        if all((x - r) % mm == 0 for r, mm in zip(rs, ms)):
            exp = (x, L)
            break
    assert m.crt(rs, ms) == exp, (rs, ms)
for _ in range(1000):
    k = random.randint(1, 5)
    ms = [random.randint(1, 10**9) for _ in range(k)]
    x0 = random.randint(0, 10**30)
    rs = [x0 % mm for mm in ms]
    x, L = m.crt(rs, ms)
    assert L > 0 and 0 <= x < L and (x0 - x) % L == 0
    assert all(L % mm == 0 for mm in ms)

for _ in range(5000):
    n = random.randint(0, 30)
    mod = random.randint(1, 30)
    a = random.randint(-40, 40)
    b = random.randint(-40, 40)
    assert m.floor_sum(n, mod, a, b) == sum((a * i + b) // mod for i in range(n))
for _ in range(100):
    n = random.randint(0, 1000)
    mod = random.randint(1, 10**9)
    a = random.randint(-10**9, 10**9)
    b = random.randint(-10**9, 10**9)
    assert m.floor_sum(n, mod, a, b) == sum((a * i + b) // mod for i in range(n))

for n in list(range(0, 400)) + [10**6, 10**9 + 7, 12345678901]:
    qr = m.quotient_ranges(n)
    pos = 1
    prev_q = None
    for l, r, q in qr:
        assert l == pos and l < r
        assert n // l == q and n // (r - 1) == q
        assert r > n or n // r != q
        assert prev_q is None or q < prev_q
        prev_q = q
        pos = r
    assert pos == n + 1
    if n <= 400:
        assert sum((r - l) * q for l, r, q in qr) == sum(n // i for i in range(1, n + 1))
    assert len(qr) <= 2 * int(n ** 0.5) + 2

for _ in range(2000):
    a = random.randint(-100, 100)
    b = random.choice([-1, 1]) * random.randint(1, 20)
    c = m.ceil_div(a, b)
    assert (c - 1) * b < a <= c * b if b > 0 else (c - 1) * b > a >= c * b
print("ok")
