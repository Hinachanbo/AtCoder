import random
from _load import load
from _tree_util import random_tree, adj, rooted, path, subtree

m = load("tree/hld")
rng = random.Random(5)
for it in range(500):
    n = rng.randint(1, 30)
    g = adj(n, random_tree(n, rng))
    root = rng.randrange(n)
    h = m.HLD(g, root)
    par, dep = rooted(g, root)
    assert h.parent == par and h.depth == dep
    assert sorted(h.pos) == list(range(n))
    for v in range(n):
        assert h.order[h.pos[v]] == v
    # light edge を辿る回数が log 以下
    for v in range(n):
        c = 0
        x = v
        while x != -1:
            x = par[h.head[x]]
            c += 1
        assert c <= n.bit_length() + 1
    for v in range(n):
        sub = subtree(g, par, v)
        l, r = h.subtree(v)
        assert sorted(h.order[l:r]) == sorted(sub) and h.size[v] == len(sub)
        l, r = h.subtree(v, edge=True)
        assert sorted(h.order[l:r]) == sorted(x for x in sub if x != v)
    for _ in range(40):
        u, v = rng.randrange(n), rng.randrange(n)
        p = path(par, dep, u, v)
        l = min(p, key=lambda x: dep[x])
        assert h.lca(u, v) == l and h.dist(u, v) == len(p) - 1
        assert h.is_ancestor(u, v) == (l == u)
        k = rng.randint(0, len(p) + 2)
        assert h.jump(u, v, k) == (p[k] if k < len(p) else -1)
        k = rng.randint(0, dep[u] + 2)
        x = u
        for _ in range(k):
            x = par[x] if x != -1 else -1
        assert h.la(u, k) == x
        for edge in (False, True):
            want = [x for x in p if not (edge and x == l)]
            segs = h.path(u, v, edge)
            assert len(segs) <= 2 * n.bit_length() + 2
            got = []
            for a, b in segs:
                assert a < b
                got += h.order[a:b]
            assert sorted(got) == sorted(want)
            got = []
            for a, b, rev in h.path_ordered(u, v, edge):
                assert a < b
                s = h.order[a:b]
                got += s[::-1] if rev else s
            assert got == want
n = 200000
g = [[] for _ in range(n)]
for i in range(n - 1):
    g[i].append(i + 1); g[i + 1].append(i)
h = m.HLD(g, 0)
assert h.path(0, n - 1) == [(0, n)] and h.la(n - 1, n - 1) == 0
print("ok")
