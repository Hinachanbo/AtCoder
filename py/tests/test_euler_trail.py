import random
from itertools import permutations
from _load import load

m = load("graph/euler_trail")
random.seed(4)


def valid(n, edges, directed, res, circuit, start):
    vs, es = res
    M = len(edges)
    assert len(vs) == M + 1 and len(es) == M
    assert sorted(es) == list(range(M))
    for i, e in enumerate(es):
        u, v = edges[e]
        a, b = vs[i], vs[i + 1]
        assert (a, b) == (u, v) or (not directed and (a, b) == (v, u))
    if circuit:
        assert vs[0] == vs[-1]
    if start is not None:
        assert vs[0] == start


def brute(n, edges, directed, circuit, start):
    M = len(edges)
    if M == 0:
        return True
    for perm in permutations(range(M)):
        # 向きも全探索
        cands = set()
        u, v = edges[perm[0]]
        cands.add((u, v))
        if not directed:
            cands.add((v, u))
        for first, cur in cands:
            # cur の後を辿る（無向の自己ループ以外は向きが一意に決まる）
            states = {cur}
            for e in perm[1:]:
                u, v = edges[e]
                ns = set()
                for c in states:
                    if c == u:
                        ns.add(v)
                    if not directed and c == v:
                        ns.add(u)
                states = ns
                if not states:
                    break
            for last in states:
                if circuit and last != first:
                    continue
                if start is not None and first != start:
                    continue
                return True
    return False


for _ in range(3000):
    n = random.randint(1, 5)
    M = random.randint(0, 6)
    edges = [(random.randrange(n), random.randrange(n)) for _ in range(M)]
    directed = random.random() < 0.5
    circuit = random.random() < 0.3
    start = random.randrange(n) if random.random() < 0.3 else None
    res = m.euler_trail(n, edges, directed, circuit, start)
    exp = brute(n, edges, directed, circuit, start)
    assert (res is not None) == exp, (n, edges, directed, circuit, start, res)
    if res is not None:
        valid(n, edges, directed, res, circuit, start)

# 大きいケース（非再帰の確認）
n = 200000
edges = [(i, (i + 1) % n) for i in range(n)]
res = m.euler_trail(n, edges, True, True)
valid(n, edges, True, res, True, None)
res = m.euler_trail(n, edges[:-1], False)
valid(n, edges[:-1], False, res, False, None)
print("ok")
