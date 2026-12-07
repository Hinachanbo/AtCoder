import random
from itertools import product
from _load import load

m = load("graph/min_cut_model")
random.seed(3)

# ProjectSelection: 全探索と比較
for _ in range(600):
    n = random.randint(1, 7)
    ps = m.ProjectSelection(n)
    terms = []
    for _ in range(random.randint(0, 10)):
        t = random.randint(0, 5)
        i = random.randrange(n)
        j = random.randrange(n)
        if t == 0:
            c0, c1 = random.randint(-9, 9), random.randint(-9, 9)
            ps.add_cost(i, c0, c1)
            terms.append(lambda x, i=i, c0=c0, c1=c1: c1 if x[i] else c0)
        elif t == 1:
            g0, g1 = random.randint(-9, 9), random.randint(-9, 9)
            ps.add_gain(i, g0, g1)
            terms.append(lambda x, i=i, g0=g0, g1=g1: -(g1 if x[i] else g0))
        elif t == 2:
            c = random.randint(0, 9)
            ps.add_penalty(i, j, c)
            terms.append(lambda x, i=i, j=j, c=c: c if x[i] == 1 and x[j] == 0 else 0)
        elif t == 3:
            c = random.randint(0, 9)
            ps.add_penalty_diff(i, j, c)
            terms.append(lambda x, i=i, j=j, c=c: c if x[i] != x[j] else 0)
        elif t == 4:
            vs = random.sample(range(n), random.randint(1, n))
            b = random.randint(0, 1)
            g = random.randint(0, 9)
            ps.add_gain_all(vs, b, g)
            terms.append(lambda x, vs=vs, b=b, g=g: -g if all(x[v] == b for v in vs) else 0)
        else:
            ps.forbid(i, j)
            terms.append(lambda x, i=i, j=j: m.INF if x[i] == 1 and x[j] == 0 else 0)
    best = min(sum(f(x) for f in terms) for x in product((0, 1), repeat=n))
    res = ps.min_cost()
    assert res == best, (res, best)
    assert ps.max_gain() == -best
    x = ps.assignment()
    assert sum(f(x) for f in terms) == best

# MaxFlowLowerBound: 小さいグラフで各辺の流量を全探索
for _ in range(1500):
    n = random.randint(2, 5)
    ne = random.randint(0, 5)
    es = []
    for _ in range(ne):
        u = random.randrange(n)
        v = random.randrange(n)
        lo = random.randint(0, 2)
        hi = lo + random.randint(0, 2)
        es.append((u, v, lo, hi))
    s, t = random.sample(range(n), 2)
    best = -1
    feas_circ = False
    for fl in product(*[range(lo, hi + 1) for _, _, lo, hi in es]):
        bal = [0] * n
        for (u, v, _, _), f in zip(es, fl):
            bal[u] -= f
            bal[v] += f
        if all(b == 0 for b in bal):
            feas_circ = True
        if all(bal[v] == 0 for v in range(n) if v != s and v != t) and bal[t] >= 0:
            best = max(best, bal[t])
    g = m.MaxFlowLowerBound(n)
    ids = [g.add_edge(*e) for e in es]
    res = g.max_flow(s, t)
    assert res == best, (res, best, es, s, t)
    if res >= 0:
        bal = [0] * n
        for i, (u, v, lo, hi) in zip(ids, es):
            f = g.edge_flow(i)
            assert lo <= f <= hi
            bal[u] -= f
            bal[v] += f
        assert bal[t] == res and bal[s] == -res
        assert all(bal[v] == 0 for v in range(n) if v != s and v != t)
    g = m.MaxFlowLowerBound(n)
    ids = [g.add_edge(*e) for e in es]
    ok = g.feasible_circulation()
    assert ok == feas_circ
    if ok:
        bal = [0] * n
        for i, (u, v, lo, hi) in zip(ids, es):
            f = g.edge_flow(i)
            assert lo <= f <= hi
            bal[u] -= f
            bal[v] += f
        assert all(b == 0 for b in bal)

# 大きめ: 深いパスでも落ちない
n = 100000
ps = m.ProjectSelection(n)
for i in range(n):
    ps.add_gain(i, 0, 1 if i % 2 else -1)
for i in range(n - 1):
    ps.forbid(i, i + 1)
assert ps.max_gain() == 1
print("ok")
