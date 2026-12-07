import random
from _load import load

m = load("graph/max_flow")
random.seed(11)

for _ in range(2500):
    n = random.randint(2, 7)
    mm = random.randint(0, 14)
    edges = [(random.randrange(n), random.randrange(n), random.randint(0, 9)) for _ in range(mm)]
    s, t = random.sample(range(n), 2)
    best = None
    for mask in range(1 << n):
        if not (mask >> s & 1) or (mask >> t & 1):
            continue
        c = sum(cap for u, v, cap in edges if (mask >> u & 1) and not (mask >> v & 1))
        if best is None or c < best:
            best = c
    mf = m.MaxFlow(n)
    for i, (u, v, c) in enumerate(edges):
        assert mf.add_edge(u, v, c) == i
    if random.random() < 0.3:
        limit = random.randint(0, 12)
        f = mf.flow(s, t, limit)
        assert f == min(limit, best)
    else:
        f = mf.flow(s, t)
        assert f == best
        cut = mf.min_cut(s)
        assert cut[s] and not cut[t]
        assert sum(c for u, v, c in edges if cut[u] and not cut[v]) == best
    bal = [0] * n
    res = mf.edges()
    assert len(res) == mm
    for i, (u, v, c, fl) in enumerate(res):
        assert (u, v, c) == edges[i] and 0 <= fl <= c
        assert mf.get_edge(i) == (u, v, c, fl)
        bal[u] -= fl
        bal[v] += fl
    for v in range(n):
        assert bal[v] == (f if v == t else -f if v == s else 0)
    # 追加で流せる（段階的に流しても合計は同じ）
    assert f + mf.flow(s, t) == best

# change_edge
mf = m.MaxFlow(3)
a = mf.add_edge(0, 1, 5)
b = mf.add_edge(1, 2, 3)
assert mf.flow(0, 2) == 3
mf.change_edge(b, 10, 3)
assert mf.flow(0, 2) == 2
assert mf.get_edge(b) == (1, 2, 10, 5)

# 深いグラフ
n = 100000
mf = m.MaxFlow(n)
for i in range(n - 1):
    mf.add_edge(i, i + 1, 2)
assert mf.flow(0, n - 1) == 2
print("ok")
