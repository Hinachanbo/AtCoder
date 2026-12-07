import random

from _load import load

m = load("ds/weighted_union_find")
random.seed(2)

for _ in range(500):
    n = random.randint(1, 10)
    uf = m.WeightedUnionFind(n)
    # 愚直: 隣接リスト上の探索で差を求める
    adj = [[] for _ in range(n)]

    def brute(a, b):
        dist = {a: 0}
        st = [a]
        while st:
            v = st.pop()
            for u, w in adj[v]:
                if u not in dist:
                    dist[u] = dist[v] + w
                    st.append(u)
        return dist.get(b)

    # 真の重みを決めておき、たまに矛盾する情報を混ぜる
    true = [random.randint(-20, 20) for _ in range(n)]
    for _ in range(random.randint(0, 30)):
        a = random.randrange(n)
        b = random.randrange(n)
        t = random.randrange(3)
        if t == 0:
            w = true[b] - true[a]
            if random.random() < 0.2:
                w += random.randint(-2, 2)
            d = brute(a, b)
            res = uf.merge(a, b, w)
            if d is None:
                assert res is True
                adj[a].append((b, w))
                adj[b].append((a, -w))
            else:
                assert res == (d == w)
        elif t == 1:
            d = brute(a, b)
            assert uf.same(a, b) == (d is not None)
            if d is not None:
                assert uf.diff(a, b) == d
        else:
            dist = [brute(a, v) for v in range(n)]
            assert uf.size(a) == sum(x is not None for x in dist)

# 長い鎖（再帰しないことの確認）
n = 200000
uf = m.WeightedUnionFind(n)
for i in range(n - 1):
    assert uf.merge(i, i + 1, 3)
assert uf.diff(0, n - 1) == 3 * (n - 1)
assert uf.diff(n - 1, 5) == -3 * (n - 6)
print("ok")
