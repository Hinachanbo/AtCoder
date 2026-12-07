import random
from itertools import product, permutations
from _load import load

m = load("math/matrix")
random.seed(6)


def rnd(n, k, mod, zero=0.0):
    return [[0 if random.random() < zero else random.randint(0, mod - 1) for _ in range(k)] for _ in range(n)]


def naive_mul(A, B, mod):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) % mod for j in range(len(B[0]))] for i in range(len(A))]


def naive_det(A, mod):
    n = len(A)
    res = 0
    for perm in permutations(range(n)):
        inv = sum(1 for i in range(n) for j in range(i) if perm[j] > perm[i])
        t = -1 if inv % 2 else 1
        for i in range(n):
            t *= A[i][perm[i]]
        res += t
    return res % mod


MODS = [2, 3, 5, 7, 998244353, 10**9 + 7]
assert m.MOD == 998244353
for _ in range(600):
    mod = random.choice(MODS + [1, 6, 10, 2**32])
    a, b, c = (random.randint(1, 5) for _ in range(3))
    A = rnd(a, b, mod, 0.3)
    B = rnd(b, c, mod, 0.3)
    assert m.mat_mul(A, B, mod) == naive_mul(A, B, mod)
    v = [random.randint(0, max(0, mod - 1)) for _ in range(b)]
    assert m.mat_vec(A, v, mod) == [r[0] for r in naive_mul(A, [[x] for x in v], mod)]
    n = random.randint(1, 4)
    S = rnd(n, n, mod)
    S0 = [r[:] for r in S]
    k = random.randint(0, 20)
    exp = [[int(i == j) % mod for j in range(n)] for i in range(n)]
    for _ in range(k):
        exp = naive_mul(exp, S, mod)
    assert m.mat_pow(S, k, mod) == exp
    assert S == S0
A = [[1, 1], [1, 0]]
assert m.mat_pow(A, 10**18)[0][1] == m.mat_pow(m.mat_pow(A, 10**9), 10**9)[0][1]
fib = [0, 1]
for _ in range(100):
    fib.append(fib[-1] + fib[-2])
assert m.mat_pow(A, 90, 10**9 + 7)[0][1] == fib[90] % (10**9 + 7)
assert m.mat_mul(A, A) == [[2, 1], [1, 1]]

for _ in range(600):
    mod = random.choice(MODS)
    n = random.randint(1, 5)
    A = rnd(n, n, mod, random.choice([0.0, 0.4, 0.7]))
    if random.random() < 0.3 and n >= 2:
        i, j = random.sample(range(n), 2)
        f = random.randint(0, mod - 1)
        A[i] = [x * f % mod for x in A[j]]
    A0 = [r[:] for r in A]
    d = m.mat_det(A, mod)
    assert d == naive_det(A, mod), (A, mod)
    inv = m.mat_inv(A, mod)
    if d == 0:
        assert inv is None
        assert m.mat_rank(A, mod) < n
    else:
        I = [[int(i == j) for j in range(n)] for i in range(n)]
        assert naive_mul(A, inv, mod) == I and naive_mul(inv, A, mod) == I
        assert m.mat_rank(A, mod) == n
    assert A == A0
# 負の値・mod 以上の値が入っていてもよい
assert m.mat_det([[-1, 2], [3, 4 + 998244353]]) == (-10) % 998244353
assert m.mat_det([]) == 1 and m.mat_rank([]) == 0

# 連立方程式: 小さい mod で全探索と比較
for _ in range(500):
    mod = random.choice([2, 3, 5])
    n = random.randint(1, 4)
    k = random.randint(1, 4)
    A = rnd(n, k, mod, random.choice([0.0, 0.5]))
    if random.random() < 0.5:
        x0 = [random.randint(0, mod - 1) for _ in range(k)]
        b = m.mat_vec(A, x0, mod)
    else:
        b = [random.randint(0, mod - 1) for _ in range(n)]
    sols = [x for x in product(range(mod), repeat=k) if m.mat_vec(A, list(x), mod) == b]
    A0 = [r[:] for r in A]
    res = m.linear_equation(A, b, mod)
    assert A == A0
    if not sols:
        assert res is None
        continue
    x, basis = res
    assert m.mat_vec(A, x, mod) == b and all(0 <= v < mod for v in x)
    rank = m.mat_rank(A, mod)
    assert len(basis) == k - rank
    assert len(sols) == mod ** len(basis)
    # 基底から生成される解の全体が全探索と一致
    gen = set()
    for cs in product(range(mod), repeat=len(basis)):
        y = x[:]
        for c, v in zip(cs, basis):
            y = [(p + c * q) % mod for p, q in zip(y, v)]
        gen.add(tuple(y))
    assert gen == set(sols)
    # 階数の愚直: 行空間の大きさ
    rows = set()
    for cs in product(range(mod), repeat=n):
        rows.add(tuple(sum(c * A[i][j] for i, c in enumerate(cs)) % mod for j in range(k)))
    assert len(rows) == mod ** rank
for _ in range(200):
    mod = 998244353
    n = random.randint(1, 6)
    k = random.randint(1, 6)
    A = rnd(n, k, mod, 0.3)
    x0 = [random.randint(0, mod - 1) for _ in range(k)]
    b = m.mat_vec(A, x0, mod)
    x, basis = m.linear_equation(A, b, mod)
    assert m.mat_vec(A, x, mod) == b
    assert len(basis) == k - m.mat_rank(A, mod)
    for v in basis:
        assert m.mat_vec(A, v, mod) == [0] * n
print("ok")
