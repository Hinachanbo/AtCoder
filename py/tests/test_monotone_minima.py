import random
from _load import load

m = load("math/monotone_minima")
random.seed(9)
INF = float("inf")


def monge(h, w):
    # 非負の「密度」の2次元累積和の符号反転 + 行・列ごとの定数 は Monge
    dens = [[random.randrange(0, 4) for _ in range(w)] for _ in range(h)]
    acc = [[0] * (w + 1) for _ in range(h + 1)]
    for i in range(h):
        for j in range(w):
            acc[i + 1][j + 1] = acc[i][j + 1] + acc[i + 1][j] - acc[i][j] + dens[i][j]
    r = [random.randrange(-20, 20) for _ in range(h)]
    c = [random.randrange(-20, 20) for _ in range(w)]
    return [[-acc[i + 1][j + 1] + r[i] + c[j] for j in range(w)] for i in range(h)]


for _ in range(500):
    h = random.randrange(1, 12)
    w = random.randrange(1, 12)
    A = monge(h, w)
    for i in range(h - 1):
        for j in range(w - 1):
            assert A[i][j] + A[i + 1][j + 1] <= A[i][j + 1] + A[i + 1][j]
    cnt = [0]

    def f(i, j):
        cnt[0] += 1
        return A[i][j]

    idx, val = m.monotone_minima(h, w, f)
    assert val == [min(row) for row in A]
    assert idx == [row.index(min(row)) for row in A]

# 分割統治 DP: 区間コスト = (区間和)^2 で K 分割
for _ in range(300):
    n = random.randrange(1, 14)
    a = [random.randrange(0, 10) for _ in range(n)]
    acc = [0]
    for x in a:
        acc.append(acc[-1] + x)
    cost = lambda i, j: (acc[j] - acc[i]) ** 2
    dp = [0] + [INF] * n
    bdp = dp[:]
    for k in range(1, n + 2):
        dp = m.divide_and_conquer_dp(dp, cost)
        nb = [INF] * (n + 1)
        for j in range(1, n + 1):
            for i in range(j):
                if bdp[i] != INF:
                    nb[j] = min(nb[j], bdp[i] + cost(i, j))
        bdp = nb
        assert dp == bdp, (a, k, dp, bdp)

# min-plus 畳み込み（b が凸）
for _ in range(1000):
    n = random.randrange(1, 12)
    k = random.randrange(1, 12)
    a = [random.randrange(-30, 30) for _ in range(n)]
    diff = sorted(random.randrange(-8, 8) for _ in range(k - 1))
    b = [random.randrange(-10, 10)]
    for d in diff:
        b.append(b[-1] + d)
    exp = [INF] * (n + k - 1)
    for i in range(n):
        for j in range(k):
            exp[i + j] = min(exp[i + j], a[i] + b[j])
    assert m.min_plus_convolution_convex(a, b) == exp, (a, b)
assert m.min_plus_convolution_convex([], [1]) == []
print("ok")
