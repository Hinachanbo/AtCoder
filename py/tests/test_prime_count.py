import random
from _load import load

m = load("math/prime_count")
random.seed(4)

N = 5000
isp = [True] * (N + 1)
isp[0] = isp[1] = False
for i in range(2, N + 1):
    if isp[i]:
        for j in range(i * i, N + 1, i):
            isp[j] = False
pc = [0] * (N + 1)
ps = [0] * (N + 1)
for i in range(1, N + 1):
    pc[i] = pc[i - 1] + isp[i]
    ps[i] = ps[i - 1] + (i if isp[i] else 0)
for n in list(range(0, 400)) + random.sample(range(400, N + 1), 150):
    assert m.prime_count(n) == pc[n], n
    assert m.prime_sum(n) == ps[n], n
    assert m.prime_sum(n, 1000) == ps[n] % 1000
    if n >= 1:
        sq, small, large = m.prime_count_table(n)
        assert sq * sq <= n < (sq + 1) ** 2
        assert small == pc[:sq + 1]
        assert large[1:] == [pc[n // i] for i in range(1, sq + 1)]
        sq, small, large = m.prime_sum_table(n)
        assert small == ps[:sq + 1]
        assert large[1:] == [ps[n // i] for i in range(1, sq + 1)]
assert m.prime_count(10 ** 6) == 78498
assert m.prime_count(10 ** 7) == 664579
assert m.prime_sum(10 ** 6) == 37550402023

# 乗法的関数の和
M = 3000
spf = list(range(M + 1))
for i in range(2, M + 1):
    if spf[i] == i:
        for j in range(i * i, M + 1, i):
            if spf[j] == j:
                spf[j] = i


def mult_table(f):
    F = [0, 1] + [0] * (M - 1)
    for i in range(2, M + 1):
        p = spf[i]
        e = 0
        x = i
        while x % p == 0:
            x //= p
            e += 1
        F[i] = F[x] * f(p, e)
    return F


funcs = [
    (lambda p, e: p ** e - p ** (e - 1), "phi"),     # F(p) = p - 1
    (lambda p, e: e + 1, "d"),                        # F(p) = 2
    (lambda p, e: (p ** (e + 1) - 1) // (p - 1), "sigma"),  # F(p) = p + 1
    (lambda p, e: -1 if e == 1 else 0, "mu"),         # F(p) = -1
    (lambda p, e: p ** e, "id"),                      # F(p) = p
]
for f, name in funcs:
    F = mult_table(f)
    pre = [0] * (M + 1)
    for i in range(1, M + 1):
        pre[i] = pre[i - 1] + F[i]
    for n in list(range(1, 150)) + random.sample(range(150, M + 1), 60):
        sq, cs, cl = m.prime_count_table(n)
        _, ss, sl = m.prime_sum_table(n)
        if name == "phi":
            a, b = 1, -1
        elif name == "d":
            a, b = 0, 2
        elif name == "sigma":
            a, b = 1, 1
        elif name == "mu":
            a, b = 0, -1
        else:
            a, b = 1, 0
        small = [a * ss[i] + b * cs[i] for i in range(sq + 1)]
        large = [0] + [a * sl[i] + b * cl[i] for i in range(1, sq + 1)]
        assert m.multiplicative_sum(n, f, small, large) == pre[n], (name, n)
        assert m.multiplicative_sum(n, f, small, large, 998244353) == pre[n] % 998244353
assert m.multiplicative_sum(0, lambda p, e: 1, [0], [0]) == 0
print("ok")
