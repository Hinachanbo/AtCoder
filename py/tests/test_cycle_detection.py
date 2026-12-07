import random
from _load import load

m = load("graph/cycle_detection")
random.seed(9)

found = [0, 0]
for _ in range(3000):
    n = random.randint(1, 7)
    mm = random.randint(0, 8)
    edges = [(random.randrange(n), random.randrange(n)) for _ in range(mm)]
    # 有向
    adj = [[] for _ in range(n)]
    indeg = [0] * n
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    q = [v for v in range(n) if indeg[v] == 0]
    for v in q:
        for t in adj[v]:
            indeg[t] -= 1
            if indeg[t] == 0:
                q.append(t)
    has = len(q) < n
    res = m.find_cycle_directed(n, edges)
    assert (res is not None) == has
    if res:
        found[0] += 1
        vs, es = res
        assert len(vs) == len(es) >= 1 and len(set(vs)) == len(vs) and len(set(es)) == len(es)
        for i in range(len(vs)):
            assert edges[es[i]] == (vs[i], vs[(i + 1) % len(vs)])
    # 無向
    par = list(range(n))

    def find(x):
        while par[x] != x:
            x = par[x]
        return x
    has = False
    for u, v in edges:
        a, b = find(u), find(v)
        if a == b:
            has = True
        par[a] = b
    res = m.find_cycle_undirected(n, edges)
    assert (res is not None) == has, (n, edges)
    if res:
        found[1] += 1
        vs, es = res
        assert len(vs) == len(es) >= 1 and len(set(vs)) == len(vs) and len(set(es)) == len(es)
        for i in range(len(vs)):
            a, b = vs[i], vs[(i + 1) % len(vs)]
            assert edges[es[i]] in ((a, b), (b, a))
assert min(found) > 300

# Functional Graph
for _ in range(2000):
    n = random.randint(1, 9)
    to = [random.randrange(n) for _ in range(n)]
    cycles, cycle_id, depth, root = m.functional_graph(to)
    on = [False] * n
    for v in range(n):
        x = v
        for _ in range(n):
            x = to[x]
        on[x] = True  # n 歩先は必ず閉路上
    for _ in range(n):
        for v in range(n):
            if on[v]:
                on[to[v]] = True
    flat = [v for c in cycles for v in c]
    assert sorted(flat) == [v for v in range(n) if on[v]]
    for c, cyc in enumerate(cycles):
        for i, v in enumerate(cyc):
            assert to[v] == cyc[(i + 1) % len(cyc)]
            assert cycle_id[v] == c
    for v in range(n):
        x, d = v, 0
        while not on[x]:
            x = to[x]
            d += 1
        assert depth[v] == d and root[v] == x and cycle_id[v] == cycle_id[x]

n = 200000
assert m.find_cycle_directed(n, [(i, i + 1) for i in range(n - 1)]) is None
vs, es = m.find_cycle_directed(n, [(i, (i + 1) % n) for i in range(n)])
assert len(vs) == n
assert m.find_cycle_undirected(n, [(i, i + 1) for i in range(n - 1)]) is None
print("ok")
