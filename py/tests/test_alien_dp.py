import random

from _load import load

m = load("dp/alien_dp")
random.seed(1)
INF = float("inf")

# 最小化: ちょうど k 区間に分けて (区間和)^2 の総和を最小化（k について凸）
for _ in range(150):
    n = random.randint(1, 9)
    a = [random.randint(0, 6) for _ in range(n)]
    s = [0]
    for x in a:
        s.append(s[-1] + x)
    # 愚直: f[k][i]
    f = [[INF] * (n + 1) for _ in range(n + 1)]
    f[0][0] = 0
    for k in range(1, n + 1):
        for i in range(1, n + 1):
            for j in range(i):
                if f[k - 1][j] < INF:
                    f[k][i] = min(f[k][i], f[k - 1][j] + (s[i] - s[j]) ** 2)
    for tie in range(3):
        def solve(lam):
            dp = [(0, 0)] + [None] * n
            for i in range(1, n + 1):
                best = None
                for j in range(i):
                    c = dp[j][0] + (s[i] - s[j]) ** 2 + lam
                    cnt = dp[j][1] + 1
                    # 同率の個数の選び方を変えても正しいこと
                    key = (c, cnt) if tie == 0 else (c, -cnt) if tie == 1 else (c, random.random())
                    if best is None or key < best[0]:
                        best = (key, (c, cnt))
                dp[i] = best[1]
            return dp[n]

        D = s[n] ** 2 + 1
        for k in range(1, n + 1):
            assert m.alien_dp(k, solve, -D, D) == f[k][n], (a, k, tie)
            assert m.alien_dp(k, solve, 0, D) == f[k][n], (a, k, tie)

# 最大化: 隣り合わない要素をちょうど k 個選んで和を最大化（k について凹）
NEG = -INF
for _ in range(200):
    n = random.randint(1, 10)
    a = [random.randint(-8, 8) for _ in range(n)]
    best = {}
    for mask in range(1 << n):
        if mask & (mask >> 1):
            continue
        k = bin(mask).count("1")
        v = sum(a[i] for i in range(n) if mask >> i & 1)
        if v > best.get(k, NEG):
            best[k] = v
    for tie in range(2):
        def solve(lam):
            # (値, 個数) の最大。x: 直前を選んでいない  y: 直前を選んだ
            sgn = 1 if tie == 0 else -1
            x = (0, 0)
            y = None
            for v in a:
                nx = x if y is None else max(x, y, key=lambda t: (t[0], sgn * t[1]))
                ny = (x[0] + v - lam, x[1] + 1)
                x, y = nx, ny
            return x if y is None else max(x, y, key=lambda t: (t[0], sgn * t[1]))

        for k in sorted(best):
            assert m.alien_dp(k, solve, -200, 200, maximize=True) == best[k], (a, k)
print("ok")
