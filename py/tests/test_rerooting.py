import random
from _load import load
from _tree_util import random_tree

m = load("tree/rerooting")
rng = random.Random(4)
MOD = 998244353


def brute(n, edges, merge, e, put_edge, put_vertex):
    g = [[] for _ in range(n)]
    for i, (a, b) in enumerate(edges):
        g[a].append((b, i)); g[b].append((a, i))

    def dfs(v, p):
        x = e
        for to, i in g[v]:
            if to != p:
                x = merge(x, put_edge(dfs(to, v), v, to, i))
        return put_vertex(x, v)
    return [dfs(r, -1) for r in range(n)]


for it in range(150):
    n = rng.randint(1, 20)
    edges = random_tree(n, rng)
    w = [rng.randint(0, 9) for _ in edges]
    a = [rng.randint(1, 9) for _ in range(n)]
    cases = [
        # 最遠距離
        (max, 0, lambda x, p, c, i: x + w[i], lambda x, v: x),
        # 距離の総和 (和, 個数)
        (lambda s, t: (s[0] + t[0], s[1] + t[1]), (0, 0),
         lambda x, p, c, i: (x[0] + x[1] * w[i], x[1]), lambda x, v: (x[0], x[1] + 1)),
        # 積の形 + 頂点・辺・向きに依存
        (lambda s, t: s * t % MOD, 1,
         lambda x, p, c, i: (x * (w[i] + 2) + a[p] * 3 + c) % MOD,
         lambda x, v: (x + a[v]) % MOD),
    ]
    for merge, e, pe, pv in cases:
        assert m.rerooting(n, edges, merge, e, pe, pv) == brute(n, edges, merge, e, pe, pv)
assert m.rerooting(0, [], max, 0, None, None) == []
n = 200000
edges = [(i, i + 1) for i in range(n - 1)]
ans = m.rerooting(n, edges, max, 0, lambda x, p, c, i: x + 1, lambda x, v: x)
assert ans[0] == n - 1 and ans[n // 2] == n // 2
# スターでも O(N)
n = 50000
edges = [(0, i) for i in range(1, n)]
ans = m.rerooting(n, edges, max, 0, lambda x, p, c, i: x + 1, lambda x, v: x)
assert ans[0] == 1 and ans[5] == 2
print("ok")
