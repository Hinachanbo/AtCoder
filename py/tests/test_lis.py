import random
from _load import load

m = load("dp/lis")
random.seed(10)
for _ in range(3000):
    n = random.randint(0, 12)
    a = [random.randint(0, 6) for _ in range(n)]
    for strict in (True, False):
        ok = (lambda x, y: x < y) if strict else (lambda x, y: x <= y)
        dp = [1] * n
        for i in range(n):
            for j in range(i):
                if ok(a[j], a[i]):
                    dp[i] = max(dp[i], dp[j] + 1)
        best = max(dp) if n else 0
        assert m.lis_length(a, strict) == best
        assert m.lis_ends(a, strict) == dp
        idx = m.lis(a, strict)
        assert len(idx) == best
        assert all(idx[i] < idx[i + 1] and ok(a[idx[i]], a[idx[i + 1]]) for i in range(len(idx) - 1))
assert m.lis_length("abcab") == 3
print("ok")
