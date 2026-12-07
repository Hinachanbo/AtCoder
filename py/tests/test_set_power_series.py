import random
from _load import load

m = load("math/set_power_series")
random.seed(5)
MOD = 998244353


def naive_conv(a, b, mod):
    size = len(a)
    res = [0] * size
    for s in range(size):
        t = s
        while True:
            res[s] += a[t] * b[s ^ t]
            if t == 0:
                break
            t = (t - 1) & s
        res[s] %= mod
    return res


def rnd(n, mod, zero=None):
    f = [random.randrange(mod) for _ in range(1 << n)]
    if zero is not None:
        f[0] = zero
    return f


for _ in range(120):
    n = random.randint(0, 7)
    mod = random.choice([MOD, 10 ** 9 + 7, 2, 1 << 30, 12])
    a = rnd(n, mod)
    b = rnd(n, mod)
    assert m.subset_convolution(a, b, mod) == naive_conv(a, b, mod)

one = lambda n: [1] + [0] * ((1 << n) - 1)
for _ in range(60):
    n = random.randint(0, 6)
    mod = random.choice([MOD, 10 ** 9 + 7])
    f = rnd(n, mod)
    if f[0] == 0:
        f[0] = 1
    g = m.sps_inv(f, mod)
    assert naive_conv(f, g, mod) == one(n)
    # exp: Σ f^k / k!
    f = rnd(n, mod, 0)
    e = m.sps_exp(f, mod)
    ref = one(n)
    term = one(n)
    for k in range(1, n + 1):
        term = naive_conv(term, f, mod)
        ik = pow(k, mod - 2, mod)
        term = [x * ik % mod for x in term]
        ref = [(x + y) % mod for x, y in zip(ref, term)]
    assert e == ref
    assert m.sps_log(e, mod) == f
    h = rnd(n, mod, 1)
    assert m.sps_exp(m.sps_log(h, mod), mod) == h
    # compose_egf
    c = [random.randrange(mod) for _ in range(n + 1 + random.randint(0, 2))]
    ref = [0] * (1 << n)
    term = one(n)
    for k in range(n + 1):
        ref = [(x + c[k] * y) % mod for x, y in zip(ref, term)]
        term = naive_conv(term, f, mod)
        ik = pow(k + 1, mod - 2, mod)
        term = [x * ik % mod for x in term]
    assert m.sps_compose_egf(c, f, mod) == ref
    # compose_poly
    p = [random.randrange(mod) for _ in range(random.randint(0, 9))]
    g = rnd(n, mod)
    ref = [0] * (1 << n)
    term = one(n)
    for coef in p:
        ref = [(x + coef * y) % mod for x, y in zip(ref, term)]
        term = naive_conv(term, g, mod)
    assert m.sps_compose_poly(p, g, mod) == ref

# 連結グラフの数え上げ: f[S] = 2^(S 内の辺数) の log が連結グラフの数
n = 6
edges = [(i, j) for i in range(n) for j in range(i + 1, n) if random.random() < 0.7]
f = []
for s in range(1 << n):
    f.append(pow(2, sum(1 for a, b in edges if s >> a & 1 and s >> b & 1), MOD))
conn = m.sps_log(f, MOD)
full = (1 << n) - 1
cnt = 0
for mask in range(1 << len(edges)):
    par = list(range(n))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for i, (a, b) in enumerate(edges):
        if mask >> i & 1:
            par[find(a)] = find(b)
    if len({find(v) for v in range(n)}) == 1:
        cnt += 1
assert conn[full] == cnt % MOD
# mod が合成数でも exp は動く
f = rnd(5, 1 << 20, 0)
e = m.sps_exp(f, 1 << 20)
assert e[0] == 1 and e[1] == f[1] and e[3] == (f[3] + f[1] * f[2]) % (1 << 20)
print("ok")
