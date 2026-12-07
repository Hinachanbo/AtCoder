import random

from _load import load

m = load("ds/rollback_union_find")
random.seed(12)


def components(n, edges):
    comp = list(range(n))
    for a, b in edges:
        ca, cb = comp[a], comp[b]
        if ca != cb:
            comp = [ca if c == cb else c for c in comp]
    return comp


# RollbackUnionFind: merge の列を愚直に持ち、undo / rollback と比較
for _ in range(300):
    n = random.randint(1, 10)
    uf = m.RollbackUnionFind(n)
    edges = []
    snaps = []
    for _ in range(50):
        t = random.randrange(7)
        a = random.randrange(n)
        b = random.randrange(n)
        comp = components(n, edges)
        if t <= 1:
            assert uf.merge(a, b) == (comp[a] != comp[b])
            edges.append((a, b))
        elif t == 2 and edges:
            uf.undo()
            edges.pop()
            snaps = [(s, k) for s, k in snaps if k <= len(edges)]
        elif t == 3:
            snaps.append((uf.snapshot(), len(edges)))
        elif t == 4 and snaps:
            s, k = snaps.pop(random.randrange(len(snaps)))
            uf.rollback(s)
            del edges[k:]
            snaps = [(s, kk) for s, kk in snaps if kk <= k]
        else:
            assert uf.same(a, b) == (comp[a] == comp[b])
            assert uf.size(a) == comp.count(comp[a])
            assert uf.count == len(set(comp))
            assert comp[uf.leader(a)] == comp[a]
    uf.rollback()
    assert uf.count == n and uf.par == [-1] * n

# OfflineDynamicConnectivity
for _ in range(400):
    n = random.randint(1, 8)
    odc = m.OfflineDynamicConnectivity(n)
    cur = []  # 現在の辺（多重辺あり）
    expect = []
    qs = []
    for _ in range(random.randint(0, 40)):
        t = random.randrange(4)
        if t == 0:
            a = random.randrange(n)
            b = random.randrange(n)
            odc.add_edge(a, b)
            cur.append((min(a, b), max(a, b)))
        elif t == 1 and cur:
            a, b = cur.pop(random.randrange(len(cur)))
            if random.random() < 0.5:
                a, b = b, a
            odc.remove_edge(a, b)
        else:
            a = random.randrange(n)
            b = random.randrange(n)
            comp = components(n, cur)
            i = odc.query()
            assert i == len(qs)
            qs.append((a, b))
            expect.append((comp[a] == comp[b], comp.count(comp[a]), len(set(comp))))
    got = [None] * len(qs)
    order = []

    def f(uf, i):
        a, b = qs[i]
        got[i] = (uf.same(a, b), uf.size(a), uf.count)
        order.append(i)

    uf = odc.run(f)
    assert got == expect
    assert order == list(range(len(qs)))
    assert uf.count == n
print("ok")
