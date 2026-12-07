import random
from _load import load
from _tree_util import random_tree, adj, rooted, subtree

m = load("tree/dsu_on_tree")
rng = random.Random(8)
calls = 0
for it in range(250):
    n = rng.randint(1, 40)
    g = adj(n, random_tree(n, rng))
    root = rng.randrange(n)
    par, dep = rooted(g, root)
    want = [sorted(subtree(g, par, v)) for v in range(n)]
    for mode in range(2):
        cur = set()
        got = [None] * n
        calls = 0

        def add(v):
            global calls
            calls += 1
            assert v not in cur
            cur.add(v)

        def remove(v):
            assert v in cur
            cur.remove(v)

        def query(v):
            assert got[v] is None
            got[v] = sorted(cur)
        if mode == 0:
            m.dsu_on_tree(g, root, add, query, remove)
        else:
            m.dsu_on_tree(g, root, add, query, reset=cur.clear)
        assert got == want
        assert calls <= n * (n.bit_length() + 1)
n = 200000
g = [[] for _ in range(n)]
for i in range(n - 1):
    g[i].append(i + 1); g[i + 1].append(i)
cnt = [0]
ans = [0] * n


def add(v):
    cnt[0] += 1


def query(v):
    ans[v] = cnt[0]


m.dsu_on_tree(g, 0, add, query, reset=lambda: cnt.__setitem__(0, 0))
assert ans[0] == n and ans[n - 1] == 1
print("ok")
