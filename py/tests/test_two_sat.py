import random
from _load import load

m = load("graph/two_sat")
random.seed(7)

sat_cnt = 0
for _ in range(2000):
    n = random.randint(1, 6)
    mm = random.randint(0, 14)
    ts = m.TwoSAT(n)
    checks = []
    for _ in range(mm):
        i, j = random.randrange(n), random.randrange(n)
        f, g = random.random() < 0.5, random.random() < 0.5
        t = random.randrange(8)
        if t <= 3:
            ts.add_clause(i, f, j, g)
            checks.append(lambda x, i=i, j=j, f=f, g=g: x[i] == f or x[j] == g)
        elif t == 4:
            ts.set_value(i, f)
            checks.append(lambda x, i=i, f=f: x[i] == f)
        elif t == 5:
            ts.add_implies(i, f, j, g)
            checks.append(lambda x, i=i, j=j, f=f, g=g: x[i] != f or x[j] == g)
        elif t == 6:
            ts.add_xor(i, j)
            checks.append(lambda x, i=i, j=j: x[i] != x[j])
        else:
            ts.add_eq(i, j)
            checks.append(lambda x, i=i, j=j: x[i] == x[j])
    exp = False
    for mask in range(1 << n):
        x = [bool(mask >> i & 1) for i in range(n)]
        if all(c(x) for c in checks):
            exp = True
            break
    res = ts.satisfiable()
    assert res == exp
    if res:
        sat_cnt += 1
        assert len(ts.answer) == n and all(c(ts.answer) for c in checks)
assert 300 < sat_cnt < 1700
print("ok")
