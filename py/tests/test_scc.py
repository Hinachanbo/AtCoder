import random
from _load import load

m = load("graph/scc")
random.seed(6)

for _ in range(2000):
    n = random.randint(1, 8)
    mm = random.randint(0, 14)
    edges = [(random.randrange(n), random.randrange(n)) for _ in range(mm)]
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
    reach = [[i == j for j in range(n)] for i in range(n)]
    for u, v in edges:
        reach[u][v] = True
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if reach[i][k] and reach[k][j]:
                    reach[i][j] = True
    k, comp = m.scc(n, adj)
    assert sorted(set(comp)) == list(range(k))
    for i in range(n):
        for j in range(n):
            assert (comp[i] == comp[j]) == (reach[i][j] and reach[j][i])
    for u, v in edges:
        assert comp[u] <= comp[v]
    groups = m.scc_groups(n, adj)
    assert len(groups) == k
    for c, g in enumerate(groups):
        assert g and all(comp[v] == c for v in g)
    assert sum(len(g) for g in groups) == n
    k2, comp2, dag = m.scc_dag(n, adj)
    assert k2 == k and comp2 == comp
    exp = [set() for _ in range(k)]
    for u, v in edges:
        if comp[u] != comp[v]:
            exp[comp[u]].add(comp[v])
    for c in range(k):
        assert len(dag[c]) == len(set(dag[c])) and set(dag[c]) == exp[c]

# 深いグラフでも再帰エラーにならない
n = 200000
adj = [[(i + 1) % n] for i in range(n)]
assert m.scc(n, adj)[0] == 1
adj[n - 1] = []
k, comp = m.scc(n, adj)
assert k == n and comp == list(range(n))
print("ok")
