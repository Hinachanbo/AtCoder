import random
from _load import load

m = load("dp/garsia_wachs")
random.seed(12)


def brute(a):
    n = len(a)
    if n <= 1:
        return 0
    pre = [0]
    for x in a:
        pre.append(pre[-1] + x)
    INF = float("inf")
    dp = [[0] * (n + 1) for _ in range(n + 1)]
    for ln in range(2, n + 1):
        for l in range(n - ln + 1):
            r = l + ln
            dp[l][r] = min(dp[l][k] + dp[k][r] for k in range(l + 1, r)) + pre[r] - pre[l]
    return dp[0][n]


def realizable(depth):
    # 葉の深さ列が順序を保った二分木で実現できるか（同じ深さの隣接を貪欲に併合）
    st = []
    for d in depth:
        st.append(d)
        while len(st) >= 2 and st[-1] == st[-2]:
            st.pop()
            st[-1] -= 1
    return st == [0]


for it in range(3000):
    n = random.randint(0, 14)
    hi = random.choice([1, 3, 10, 1000])
    a = [random.randint(0, hi) for _ in range(n)]
    exp = brute(a)
    assert m.garsia_wachs(a) == exp, (a, exp)
    c, dep = m.garsia_wachs_depth(a)
    assert c == exp and len(dep) == n
    assert sum(x * d for x, d in zip(a, dep)) == exp
    if n:
        assert realizable(dep), (a, dep)
print("ok")
