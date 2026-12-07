import random
from _load import load
from _tree_util import random_tree, adj, rooted, path, subtree

m = load("tree/euler_tour")
rng = random.Random(3)
for it in range(500):
    n = rng.randint(1, 30)
    g = adj(n, random_tree(n, rng))
    root = rng.randrange(n)
    et = m.EulerTour(g, root)
    par, dep = rooted(g, root)
    assert et.parent == par and et.depth == dep
    assert sorted(et.order) == list(range(n))
    a = [rng.randint(-9, 9) for _ in range(n)]
    seq = et.to_seq(a)
    seq2 = [0] * (2 * n)
    assert sorted(et.down + et.up) == list(range(2 * n))
    for v in range(n):
        assert et.order[et.tin[v]] == v
        seq2[et.down[v]] += a[v]
        seq2[et.up[v]] -= a[v]
    for v in range(n):
        sub = subtree(g, par, v)
        assert sorted(et.order[et.tin[v]:et.tout[v]]) == sorted(sub)
        assert et.subtree_size(v) == len(sub)
        assert sum(seq[et.tin[v]:et.tout[v]]) == sum(a[x] for x in sub)
        assert sum(seq2[:et.down[v] + 1]) == sum(a[x] for x in path(par, dep, root, v))
        u = rng.randrange(n)
        assert et.is_ancestor(u, v) == (v in subtree(g, par, u))
n = 200000
g = [[] for _ in range(n)]
for i in range(n - 1):
    g[i].append(i + 1); g[i + 1].append(i)
et = m.EulerTour(g, 0)
assert et.tout[0] == n and et.tin[n - 1] == n - 1
print("ok")
