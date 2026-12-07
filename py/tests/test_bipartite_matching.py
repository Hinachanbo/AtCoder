import random
from _load import load

m = load("graph/bipartite_matching")
random.seed(13)

for _ in range(3000):
    L = random.randint(0, 7)
    R = random.randint(0, 7)
    mm = random.randint(0, 16) if L and R else 0
    edges = [(random.randrange(L), random.randrange(R)) for _ in range(mm)]
    g = [[] for _ in range(L)]
    for l, r in edges:
        g[l].append(r)
    # bit DP による最大マッチング
    dp = {0: 0}
    for l in range(L):
        nd = dict(dp)
        for mask, c in dp.items():
            for r in g[l]:
                if not mask >> r & 1:
                    k = mask | 1 << r
                    if nd.get(k, -1) < c + 1:
                        nd[k] = c + 1
        dp = nd
    best = max(dp.values())
    bm = m.BipartiteMatching(L, R)
    for l, r in edges:
        bm.add_edge(l, r)
    assert bm.solve() == best
    mt = bm.matching()
    assert len(mt) == best
    es = set(edges)
    assert all(e in es for e in mt)
    assert len({l for l, _ in mt}) == best and len({r for _, r in mt}) == best
    for l, r in mt:
        assert bm.match_l[l] == r and bm.match_r[r] == l
    assert sum(1 for x in bm.match_l if x != -1) == best
    assert sum(1 for x in bm.match_r if x != -1) == best
    cl, cr = bm.min_vertex_cover()
    assert len(cl) + len(cr) == best
    scl, scr = set(cl), set(cr)
    assert all(l in scl or r in scr for l, r in edges)
    il, ir = bm.max_independent_set()
    assert sorted(il + cl) == list(range(L)) and sorted(ir + cr) == list(range(R))
    assert bm.solve() == best  # 2回呼んでも同じ

# 深い増加路
n = 100000
bm = m.BipartiteMatching(n, n)
for i in range(n):
    bm.add_edge(i, i)
    if i + 1 < n:
        bm.add_edge(i + 1, i)
assert bm.solve() == n
print("ok")
