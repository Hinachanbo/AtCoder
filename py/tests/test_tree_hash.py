import random

from _load import load

m = load("tree/tree_hash")
random.seed(1)


def rand_tree(n):
    kind = random.randrange(3)
    g = [[] for _ in range(n)]
    for i in range(1, n):
        p = random.randrange(i) if kind == 0 else i - 1 if kind == 1 else random.randrange(max(0, i - 2), i)
        g[p].append(i)
        g[i].append(p)
    return g


def canon(g, v, p):
    # AHU の正準形（小さい木なので再帰でよい）
    return "(" + "".join(sorted(canon(g, c, v) for c in g[v] if c != p)) + ")"


def canon_unrooted(g):
    return min(canon(g, r, -1) for r in range(len(g)))


def relabel(g):
    n = len(g)
    perm = list(range(n))
    random.shuffle(perm)
    h = [[] for _ in range(n)]
    for v in range(n):
        for c in g[v]:
            h[perm[v]].append(perm[c])
    for row in h:
        random.shuffle(row)
    return h, perm


# 根付き: 部分木ハッシュが一致 ⇔ 正準形が一致（別の木どうしも含めて）
table = {}
for _ in range(600):
    n = random.randint(1, 9)
    g = rand_tree(n)
    root = random.randrange(n)
    h = m.rooted_tree_hash(g, root)
    par = [-1] * n
    order = [root]
    for v in order:
        for c in g[v]:
            if c != par[v]:
                par[c] = v
                order.append(c)
    for v in range(n):
        c = canon(g, v, par[v])
        assert table.setdefault(c, h[v]) == h[v]
    g2, perm = relabel(g)
    h2 = m.rooted_tree_hash(g2, perm[root])
    for v in range(n):
        assert h[v] == h2[perm[v]]
assert len(set(table.values())) == len(table)

# 根なし
table = {}
for _ in range(1500):
    n = random.randint(1, 9)
    g = rand_tree(n)
    x = m.tree_hash(g)
    assert table.setdefault(canon_unrooted(g), x) == x
    g2, _ = relabel(g)
    assert m.tree_hash(g2) == x
    # 重心
    cs = m.tree_centroids(g)
    exp = []
    for v in range(n):
        worst = 0
        for c in g[v]:
            seen = {v, c}
            st = [c]
            while st:
                u = st.pop()
                for w in g[u]:
                    if w not in seen:
                        seen.add(w)
                        st.append(w)
            worst = max(worst, len(seen) - 1)
        if 2 * worst <= n:
            exp.append(v)
    assert cs == exp and 1 <= len(cs) <= 2
assert len(set(table.values())) == len(table)

# 深い木で落ちない
n = 200000
g = [[] for _ in range(n)]
for i in range(1, n):
    g[i - 1].append(i)
    g[i].append(i - 1)
assert len(set(m.rooted_tree_hash(g, 0))) == n
m.tree_hash(g)
print("ok")
