import random
from _load import load

m = load("graph/doubling")
random.seed(10)

for _ in range(500):
    n = random.randint(1, 8)
    to = [random.randrange(n) for _ in range(n)]
    max_k = random.choice([0, 1, 2, 7, 8, 100, 10 ** 18])
    w = [random.randint(-5, 5) for _ in range(n)]
    s = ["abcdefgh"[i] for i in range(n)]
    db = m.Doubling(to, max_k)
    dbw = m.Doubling(to, max_k, w)
    # 文字列連結（非可換）は表が指数的に長くなるので小さい max_k のときだけ
    dbs = m.Doubling(to, min(max_k, 8), s, lambda a, b: a + b, "")
    for _ in range(20):
        v = random.randrange(n)
        k = random.randint(0, min(max_k, 60))
        x, tot, st = v, 0, ""
        for _ in range(k):
            tot += w[x]
            st += s[x]
            x = to[x]
        assert db.jump(v, k) == x
        assert dbw.jump_prod(v, k) == (x, tot)
        if k <= min(max_k, 8):
            assert dbs.jump_prod(v, k) == (x, st)
    if max_k == 10 ** 18:
        # 周期性を使った検算
        v = random.randrange(n)
        k = random.randint(10 ** 17, 10 ** 18)
        seen = {}
        x, i = v, 0
        while x not in seen:
            seen[x] = i
            x = to[x]
            i += 1
        mu, lam = seen[x], i - seen[x]
        r = mu + (k - mu) % lam
        y = v
        for _ in range(r):
            y = to[y]
        assert db.jump(v, k) == y

# max_jump: 根に向かう木（to[根] = 根）で、深さ >= d の祖先のうち最も上
for _ in range(300):
    n = random.randint(1, 30)
    par = [0] + [random.randrange(i) for i in range(1, n)]
    dep = [0] * n
    for i in range(1, n):
        dep[i] = dep[par[i]] + 1
    db = m.Doubling(par, n)
    for _ in range(10):
        v = random.randrange(n)
        d = random.randint(0, dep[v])
        k, u = db.max_jump(v, lambda x: dep[x] >= d)
        if d == 0:
            assert u == 0 and k >= dep[v]
        else:
            assert k == dep[v] - d and dep[u] == d and db.jump(v, k) == u
print("ok")
