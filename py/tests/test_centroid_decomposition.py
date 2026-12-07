import random
from _load import load
from _tree_util import random_tree, adj

m = load("tree/centroid_decomposition")
rng = random.Random(6)


def comp(g, s, used):
    res = [s]
    seen = {s}
    for v in res:
        for to in g[v]:
            if not used[to] and to not in seen:
                seen.add(to)
                res.append(to)
    return res


for it in range(250):
    n = rng.randint(1, 40)
    edges = random_tree(n, rng)
    if it % 5 == 0 and edges:
        # 森
        edges = [e for e in edges if rng.random() < 0.7]
    g = adj(n, edges)
    order, cpar, cdepth = m.centroid_decomposition(g)
    assert sorted(order) == list(range(n))
    used = [False] * n
    where = {}
    for c in order:
        cs = comp(g, c, used)
        tot = len(cs)
        p = cpar[c]
        if p == -1:
            assert cdepth[c] == 0
        else:
            assert used[p] and cdepth[c] == cdepth[p] + 1
            # c の成分は p を取り除いた直後の p の隣接成分
            assert where[c] == p
        used[c] = True
        for s in g[c]:
            if not used[s]:
                sub = comp(g, s, used)
                assert len(sub) * 2 <= tot
                for x in sub:
                    where[x] = c
        assert (1 << cdepth[c]) <= n
n = 200000
g = [[] for _ in range(n)]
for i in range(n - 1):
    g[i].append(i + 1); g[i + 1].append(i)
order, cpar, cdepth = m.centroid_decomposition(g)
assert max(cdepth) <= 18 and len(order) == n
print("ok")
