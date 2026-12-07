import random
from _load import load
from _tree_util import random_tree, adj, rooted, path

m = load("tree/auxiliary_tree")
rng = random.Random(7)
for it in range(120):
    n = rng.randint(1, 30)
    g = adj(n, random_tree(n, rng))
    root = rng.randrange(n)
    aux = m.AuxiliaryTree(g, root)
    par, dep = rooted(g, root)
    assert aux.depth == dep
    assert aux.build([]) == ([], [])

    def lca(u, v):
        return min(path(par, dep, u, v), key=lambda x: dep[x])
    for _ in range(8):
        k = rng.randint(1, n)
        vs = [rng.randrange(n) for _ in range(k)]
        if rng.random() < 0.5:
            vs = list(set(vs))
        u, v = rng.choice(vs), rng.choice(vs)
        assert aux.lca(u, v) == lca(u, v)
        # 愚直: LCA で閉じるまで追加
        s = set(vs)
        while True:
            t = set(lca(a, b) for a in s for b in s)
            if t <= s:
                break
            s |= t
        nodes, ps = aux.build(vs)
        assert len(nodes) == len(set(nodes)) and set(nodes) == s
        assert len(nodes) <= 2 * len(set(vs)) - 1
        assert [aux.tin[x] for x in nodes] == sorted(aux.tin[x] for x in nodes)
        for x, p in zip(nodes, ps):
            y = par[x]
            while y != -1 and y not in s:
                y = par[y]
            assert p == y
        assert ps[0] == -1 and ps.count(-1) == 1
n = 200000
g = [[] for _ in range(n)]
for i in range(n - 1):
    g[i].append(i + 1); g[i + 1].append(i)
aux = m.AuxiliaryTree(g, 0)
assert aux.build([n - 1, 5, 100]) == ([5, 100, n - 1], [-1, 5, 100])
print("ok")
