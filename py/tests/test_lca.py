import random
from _load import load
from _tree_util import random_tree, adj, rooted, path

m = load("tree/lca")
rng = random.Random(1)
for it in range(200):
    n = rng.randint(1, 30)
    g = adj(n, random_tree(n, rng))
    root = rng.randrange(n)
    t = m.LCA(g, root)
    par, dep = rooted(g, root)
    assert t.parent == par and t.depth == dep
    for _ in range(40):
        u, v = rng.randrange(n), rng.randrange(n)
        p = path(par, dep, u, v)
        l = min(p, key=lambda x: dep[x])
        assert t.lca(u, v) == l
        assert t.dist(u, v) == len(p) - 1
        k = rng.randint(0, len(p) + 2)
        assert t.jump(u, v, k) == (p[k] if k < len(p) else -1)
        k = rng.randint(0, dep[u] + 2)
        x = u
        for _ in range(k):
            x = par[x] if x != -1 else -1
        assert t.la(u, k) == x
        x = rng.randrange(n)
        assert t.is_on_path(u, v, x) == (x in p)
# 深い木でも落ちない
n = 200000
g = [[] for _ in range(n)]
for i in range(n - 1):
    g[i].append(i + 1); g[i + 1].append(i)
t = m.LCA(g, 0)
assert t.lca(n - 1, 5) == 5 and t.la(n - 1, n - 1) == 0 and t.dist(3, n - 1) == n - 4
print("ok")
