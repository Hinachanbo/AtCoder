"""木テスト用の共通関数（愚直解）"""
import random


def random_tree(n, rng, kind=None):
    """辺リストを返す。kind: 0=ランダム, 1=パス, 2=スター, 3=深め"""
    if kind is None:
        kind = rng.randrange(4)
    edges = []
    for v in range(1, n):
        if kind == 0:
            p = rng.randrange(v)
        elif kind == 1:
            p = v - 1
        elif kind == 2:
            p = 0
        else:
            p = rng.randrange(max(0, v - 3), v)
        edges.append((p, v))
    # 頂点番号をシャッフル
    perm = list(range(n))
    rng.shuffle(perm)
    edges = [(perm[a], perm[b]) if rng.random() < 0.5 else (perm[b], perm[a]) for a, b in edges]
    rng.shuffle(edges)
    return edges


def adj(n, edges):
    g = [[] for _ in range(n)]
    for a, b in edges:
        g[a].append(b)
        g[b].append(a)
    return g


def rooted(g, root):
    """(parent, depth) を BFS で"""
    n = len(g)
    par = [-1] * n
    dep = [-1] * n
    dep[root] = 0
    q = [root]
    for v in q:
        for to in g[v]:
            if dep[to] == -1:
                dep[to] = dep[v] + 1
                par[to] = v
                q.append(to)
    return par, dep


def path(par, dep, u, v):
    """u から v へのパスの頂点列"""
    a, b = [u], [v]
    while u != v:
        if dep[u] >= dep[v]:
            u = par[u]
            a.append(u)
        else:
            v = par[v]
            b.append(v)
    return a + b[::-1][1:]


def subtree(g, par, v):
    res = [v]
    for x in res:
        for to in g[x]:
            if to != par[x]:
                res.append(to)
    return res
