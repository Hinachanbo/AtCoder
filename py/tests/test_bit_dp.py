import random
from itertools import permutations, product, combinations
from _load import load

m = load("misc/bit_dp")
random.seed(6)

for _ in range(300):
    n = random.randint(0, 8)
    mask = random.randrange(1 << n)
    exp = sorted((t for t in range(1 << n) if t & mask == t), reverse=True)
    assert list(m.subsets(mask)) == exp
    exp = [t for t in range(1 << n) if t & mask == mask]
    assert list(m.supersets(mask, n)) == exp
    k = random.randint(0, n + 1)
    exp = [t for t in range(1 << n) if bin(t).count("1") == k]
    assert list(m.combinations_mask(n, k)) == exp

for _ in range(300):
    n = random.randint(1, 7)
    dist = [[random.choice([m.INF, random.randint(1, 20), random.randint(1, 20)]) for _ in range(n)] for _ in range(n)]
    start = random.randrange(n)
    for cycle in (True, False):
        best = m.INF
        others = [v for v in range(n) if v != start]
        for p in permutations(others):
            path = [start] + list(p)
            c = sum(dist[path[i]][path[i + 1]] for i in range(n - 1))
            if cycle and n > 1:
                c += dist[path[-1]][start]
            if c < best:
                best = c
        assert m.tsp(dist, start, cycle) == best, (dist, start, cycle)

for _ in range(400):
    n = random.randint(0, 7)
    p = random.random()
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if random.random() < p]
    if n and random.random() < 0.2:
        edges.append((0, 0))
    # 彩色数
    exp = 0
    if n:
        for k in range(1, n + 1):
            if any(all(c[u] != c[v] for u, v in edges if u != v) for c in product(range(k), repeat=n)):
                exp = k
                break
    assert m.chromatic_number(n, edges) == exp
    # 最大独立集合・最大クリーク
    es = set()
    for u, v in edges:
        if u != v:
            es.add((u, v))
            es.add((v, u))
    bi = bc = 0
    for s in range(1 << n):
        vs = [v for v in range(n) if (s >> v) & 1]
        if all((a, b) not in es for a, b in combinations(vs, 2)):
            bi = max(bi, len(vs))
        if all((a, b) in es for a, b in combinations(vs, 2)):
            bc = max(bc, len(vs))
    r = m.max_independent_set(n, edges)
    assert len(r) == bi and all((a, b) not in es for a, b in combinations(r, 2))
    r = m.max_clique(n, edges)
    assert len(r) == bc and all((a, b) in es for a, b in combinations(r, 2))

# 中規模: DP（部分集合全探索）と比較
for _ in range(8):
    n = random.randint(13, 16)
    p = random.choice([0.1, 0.2, 0.5])
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if random.random() < p]
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    dp = [0] * (1 << n)
    for s in range(1, 1 << n):
        v = (s & -s).bit_length() - 1
        t = s & (s - 1)
        dp[s] = max(dp[t], dp[t & ~adj[v]] + 1)
    assert len(m.max_independent_set(n, edges)) == dp[-1]

# N = 40 が現実的な時間で終わること
n = 40
edges = [(u, v) for u in range(n) for v in range(u + 1, n) if random.random() < 0.15]
r = m.max_independent_set(n, edges)
es = set(edges)
assert all((a, b) not in es for a, b in combinations(r, 2))
print("ok")
