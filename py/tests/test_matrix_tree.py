import random
from itertools import combinations

from _load import load

m = load("graph/matrix_tree")
random.seed(1)


def reach_all(n, adj, root):
    seen = {root}
    st = [root]
    while st:
        v = st.pop()
        for c in adj[v]:
            if c not in seen:
                seen.add(c)
                st.append(c)
    return len(seen) == n


for _ in range(400):
    n = random.randint(1, 5)
    ne = random.randint(0, 8)
    weighted = random.randrange(2)
    edges = []
    for _ in range(ne):
        u, v = random.randrange(n), random.randrange(n)
        edges.append((u, v, random.randint(0, 4)) if weighted else (u, v))
    mod = random.choice([998244353, 10 ** 9 + 7, 7, 12, 1, 2 ** 10, 1000])
    wt = lambda e: e[2] if weighted else 1

    # 無向
    exp = 0
    for sub in combinations(range(ne), n - 1):
        adj = [[] for _ in range(n)]
        w = 1
        for i in sub:
            u, v = edges[i][0], edges[i][1]
            adj[u].append(v)
            adj[v].append(u)
            w *= wt(edges[i])
        if reach_all(n, adj, 0):
            exp += w
    assert m.count_spanning_trees(n, edges, mod) == exp % mod, (n, edges, mod)

    # 有向
    root = random.randrange(n)
    exp_out = exp_in = 0
    for sub in combinations(range(ne), n - 1):
        adj = [[] for _ in range(n)]
        radj = [[] for _ in range(n)]
        w = 1
        for i in sub:
            u, v = edges[i][0], edges[i][1]
            adj[u].append(v)
            radj[v].append(u)
            w *= wt(edges[i])
        if reach_all(n, adj, root):
            exp_out += w
        if reach_all(n, radj, root):
            exp_in += w
    assert m.count_directed_spanning_trees(n, edges, root, mod) == exp_out % mod, (n, edges, root, mod)
    assert m.count_directed_spanning_trees(n, edges, root, mod, to_root=True) == exp_in % mod

# ケイリーの公式: 完全グラフ K_n の全域木は n^(n-2)
for n in range(2, 30):
    edges = [(i, j) for i in range(n) for j in range(i)]
    assert m.count_spanning_trees(n, edges, 998244353) == pow(n, n - 2, 998244353)
print("ok")
