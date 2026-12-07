import random
from _load import load

m = load("graph/kruskal")
random.seed(4)


def comps(n, es):
    par = list(range(n))

    def find(x):
        while par[x] != x:
            x = par[x]
        return x
    k = n
    for u, v, _ in es:
        a, b = find(u), find(v)
        if a != b:
            par[a] = b
            k -= 1
    return k


for _ in range(600):
    n = random.randint(1, 6)
    mm = random.randint(0, 9)
    edges = [(random.randrange(n), random.randrange(n), random.randint(-5, 10)) for _ in range(mm)]
    k = comps(n, edges)
    best = None
    for mask in range(1 << mm):
        if bin(mask).count("1") != n - k:
            continue
        sub = [edges[i] for i in range(mm) if mask >> i & 1]
        if comps(n, sub) == k:
            c = sum(e[2] for e in sub)
            if best is None or c < best:
                best = c
    cost, used = m.kruskal(n, edges)
    assert cost == best
    assert len(used) == n - k and len(set(used)) == len(used)
    sub = [edges[i] for i in used]
    assert comps(n, sub) == k and sum(e[2] for e in sub) == cost
print("ok")
