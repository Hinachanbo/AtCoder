import random
from _load import load

m = load("graph/lowlink")
random.seed(8)


def count_comps(n, edges, skip_v=-1):
    par = list(range(n))

    def find(x):
        while par[x] != x:
            x = par[x]
        return x
    for u, v in edges:
        if u == skip_v or v == skip_v:
            continue
        par[find(u)] = find(v)
    return len({find(v) for v in range(n) if v != skip_v}), [find(v) for v in range(n)]


def is_block(S, edges):
    # 誘導部分グラフが連結かつ関節点を持たないか
    S = list(S)
    idx = {v: i for i, v in enumerate(S)}
    es = [(idx[u], idx[v]) for u, v in edges if u in idx and v in idx and u != v]
    k = len(S)
    if k == 1:
        return True
    if count_comps(k, es)[0] != 1:
        return False
    if k == 2:
        return True
    return all(count_comps(k, es, v)[0] == 1 for v in range(k))


for _ in range(2500):
    n = random.randint(1, 7)
    mm = random.randint(0, 10)
    edges = [(random.randrange(n), random.randrange(n)) for _ in range(mm)]
    ll = m.LowLink(n, edges)
    base, _ = count_comps(n, edges)
    exp_bridges = [i for i in range(mm) if count_comps(n, edges[:i] + edges[i + 1:])[0] > base]
    assert ll.bridges == exp_bridges, (n, edges)
    assert [i for i in range(mm) if ll.is_bridge[i]] == exp_bridges
    exp_arts = [v for v in range(n) if count_comps(n, edges, v)[0] > base - (0 if any(v in e for e in edges) or True else 0)]
    # 頂点 v を消すと（v 自身の分を除いた）成分数が増えるか
    exp_arts = []
    for v in range(n):
        iso = all(u == w for u, w in edges if u == v or w == v)
        if iso:
            continue
        if count_comps(n, edges, v)[0] > base:
            exp_arts.append(v)
    assert ll.articulations == exp_arts, (n, edges)
    assert [v for v in range(n) if ll.is_articulation[v]] == exp_arts
    # 二辺連結成分
    k, comp = ll.two_edge_connected_components()
    k2, lab = count_comps(n, [e for i, e in enumerate(edges) if i not in exp_bridges])
    assert k == k2 and sorted(set(comp)) == list(range(k))
    for i in range(n):
        for j in range(n):
            assert (comp[i] == comp[j]) == (lab[i] == lab[j])
    # 二重頂点連結成分
    cands = []
    for mask in range(1, 1 << n):
        S = [v for v in range(n) if mask >> v & 1]
        if is_block(S, edges):
            cands.append(mask)
    exp_blocks = sorted(sorted(v for v in range(n) if c >> v & 1)
                        for c in cands if not any(d != c and d & c == c for d in cands))
    blocks = ll.biconnected_components()
    assert sorted(sorted(b) for b in blocks) == exp_blocks, (n, edges, blocks, exp_blocks)
    assert all(len(set(b)) == len(b) for b in blocks)
    kb, tree = ll.block_cut_tree()
    assert kb == len(blocks) and len(tree) == n + kb
    for v in range(n):
        assert (len(tree[v]) >= 2) == ll.is_articulation[v]
        assert sorted(tree[v]) == [n + i for i, b in enumerate(blocks) if v in b]
    for i, b in enumerate(blocks):
        assert sorted(tree[n + i]) == sorted(b)
    # 森になっている
    te = sum(len(t) for t in tree) // 2
    tcomps = count_comps(n + kb, [(u, v) for u in range(n + kb) for v in tree[u] if u < v])[0]
    assert te == n + kb - tcomps and tcomps == base

n = 200000
ll = m.LowLink(n, [(i, i + 1) for i in range(n - 1)])
assert len(ll.bridges) == n - 1 and len(ll.articulations) == n - 2
print("ok")
