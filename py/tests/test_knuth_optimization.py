import random

from _load import load

m = load("dp/knuth_optimization")
random.seed(1)
INF = float("inf")

for _ in range(400):
    n = random.randint(1, 12)
    a = [random.randint(0, 20) for _ in range(n)]
    s = [0]
    for x in a:
        s.append(s[-1] + x)
    kind = random.randrange(2)
    if kind == 0:
        cost = lambda i, j: s[j] - s[i]
    else:
        # (区間和)^2 + 長さ も Monge かつ単調
        cost = lambda i, j: (s[j] - s[i]) ** 2 + (j - i)
    dp, opt = m.knuth_optimization(n, cost, need_opt=True)
    assert m.knuth_optimization(n, cost) == dp
    exp = [[0] * (n + 1) for _ in range(n + 1)]
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length
            exp[i][j] = min(exp[i][k] + exp[k][j] for k in range(i + 1, j)) + cost(i, j)
    for i in range(n + 1):
        for j in range(i + 1, n + 1):
            assert dp[i][j] == exp[i][j], (a, i, j)
            if j - i >= 2:
                k = opt[i][j]
                assert i < k < j and exp[i][k] + exp[k][j] + cost(i, j) == exp[i][j]
print("ok")
