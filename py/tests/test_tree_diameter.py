import random
from _load import load
from _tree_util import random_tree, adj

m = load("tree/tree_diameter")
rng = random.Random(2)


def all_dist(n, wg):
    res = []
    for s in range(n):
        d = [-1] * n
        d[s] = 0
        st = [s]
        while st:
            v = st.pop()
            for to, w in wg[v]:
                if d[to] == -1:
                    d[to] = d[v] + w
                    st.append(to)
        res.append(d)
    return res


for it in range(600):
    n = rng.randint(1, 25)
    edges = random_tree(n, rng)
    weighted = it % 2 == 1
    ws = [rng.randint(0, 5) if weighted else 1 for _ in edges]
    wg = [[] for _ in range(n)]
    for (a, b), w in zip(edges, ws):
        wg[a].append((b, w)); wg[b].append((a, w))
    g = wg if weighted else adj(n, edges)
    D = all_dist(n, wg)
    d, p = m.tree_diameter(g, weighted)
    assert d == max(max(r) for r in D)
    # パスが正しい
    assert len(set(p)) == len(p)
    s = 0
    for a, b in zip(p, p[1:]):
        ww = [w for to, w in wg[a] if to == b]
        assert len(ww) == 1
        s += ww[0]
    assert s == d and D[p[0]][p[-1]] == d
    assert m.tree_eccentricity(g, weighted) == [max(r) for r in D]
n = 200000
g = [[] for _ in range(n)]
for i in range(n - 1):
    g[i].append(i + 1); g[i + 1].append(i)
d, p = m.tree_diameter(g)
assert d == n - 1 and len(p) == n
print("ok")
