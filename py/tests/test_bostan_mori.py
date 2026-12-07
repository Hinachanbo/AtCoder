import random
from _load import load

m = load("math/bostan_mori")
random.seed(3)


def naive_rec(a, c, n, mod):
    a = [x % mod for x in a]
    d = len(c)
    while len(a) <= n:
        a.append(sum(c[j] * a[-1 - j] for j in range(d)) % mod)
    return a[n]


def naive_frac(p, q, n, mod):
    # [x^n] P/Q
    iq = pow(q[0], mod - 2, mod)
    r = []
    for i in range(n + 1):
        s = p[i] if i < len(p) else 0
        for j in range(1, min(i, len(q) - 1) + 1):
            s -= q[j] * r[i - j]
        r.append(s * iq % mod)
    return r[n]


for mod in (998244353, 10**9 + 7, 7):
    for _ in range(300):
        d = random.choice([1, 2, 3, 5, 10])
        c = [random.randrange(mod) for _ in range(d)]
        a = [random.randrange(mod) for _ in range(d + random.choice([0, 0, 3]))]
        if len(a) > d:
            a = [naive_rec(a[:d], c, i, mod) for i in range(len(a))]
        n = random.choice([0, 1, 2, d - 1, d, d + 1, 50, 200])
        assert m.linear_recurrence(a, c, n, mod) == naive_rec(a[:d], c, n, mod)

        q = [random.randrange(1, mod)] + [random.randrange(mod) for _ in range(random.choice([0, 1, 4, 9]))]
        p = [random.randrange(mod) for _ in range(random.choice([0, 1, 3, 12]))]
        n = random.choice([0, 1, 2, 7, 30, 100])
        assert m.bostan_mori(p, q, n, mod) == naive_frac(p, q, n, mod)

# NTT 経路（d が大きい）
mod = 998244353
for d in (41, 64, 100):
    c = [random.randrange(mod) for _ in range(d)]
    a = [random.randrange(mod) for _ in range(d)]
    for n in (d, 3 * d + 1, 1000):
        assert m.linear_recurrence(a, c, n) == naive_rec(a, c, n, mod)

# フィボナッチ（巨大な n）: 行列累乗と比較
def fib(n, mod):
    def mul(x, y):
        return [[sum(x[i][k] * y[k][j] for k in range(2)) % mod for j in range(2)] for i in range(2)]
    r = [[1, 0], [0, 1]]
    b = [[1, 1], [1, 0]]
    while n:
        if n & 1:
            r = mul(r, b)
        b = mul(b, b)
        n >>= 1
    return r[0][1]


for n in (10**18, 10**18 + 7, 123456789012345):
    for mod in (998244353, 10**9 + 7):
        assert m.linear_recurrence([0, 1], [1, 1], n, mod) == fib(n, mod)
# 次数が大きい場合（NTT 版の経路）を愚直な漸化式と比較
MODB = 998244353
random.seed(11)
for it in range(30):
    d = random.randint(41, 100)
    c = [random.randrange(MODB) for _ in range(d)]
    a = [random.randrange(MODB) for _ in range(d)]
    seq = a[:]
    for _ in range(400):
        seq.append(sum(c[j] * seq[-1 - j] for j in range(d)) % MODB)
    for n in (d, d + 1, random.randrange(d, len(seq)), len(seq) - 1):
        assert m.linear_recurrence(a, c, n) == seq[n]
    # 分子の次数が分母以上の場合: P/Q = 多項式 + P'/Q
    q = [1] + [(-x) % MODB for x in c]
    p = [random.randrange(MODB) for _ in range(random.randint(d, 3 * d))]
    ser = []
    for i in range(300):
        v = p[i] if i < len(p) else 0
        for j in range(1, min(i, d) + 1):
            v -= q[j] * ser[i - j]
        ser.append(v % MODB)
    for n in (0, 1, d, 299, random.randrange(300)):
        assert m.bostan_mori(p, q, n) == ser[n]
print("ok")
