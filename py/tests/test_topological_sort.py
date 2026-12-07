import random
from itertools import permutations
from _load import load

m = load("graph/topological_sort")
random.seed(5)

for _ in range(1500):
    n = random.randint(1, 6)
    mm = random.randint(0, 9)
    if random.random() < 0.6:
        perm = list(range(n))
        random.shuffle(perm)
        edges = []
        for _ in range(mm):
            a, b = random.randrange(n), random.randrange(n)
            if a != b:
                edges.append((perm[min(a, b)], perm[max(a, b)]))
    else:
        edges = [(random.randrange(n), random.randrange(n)) for _ in range(mm)]
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
    valid = []
    for p in permutations(range(n)):
        pos = [0] * n
        for i, v in enumerate(p):
            pos[v] = i
        if all(pos[u] < pos[v] for u, v in edges):
            valid.append(list(p))
    order = m.topological_sort(n, adj)
    lex = m.topological_sort_lex_min(n, adj)
    if not valid:
        assert order is None and lex is None
        assert not m.is_unique_topological_order(n, adj)
    else:
        assert order in valid
        assert lex == valid[0]
        assert m.is_unique_topological_order(n, adj) == (len(valid) == 1)
print("ok")
