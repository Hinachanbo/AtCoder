class HLD:
    """
    HL分解（Heavy-Light Decomposition）
    木を「列」に並べ替え、パスを O(log N) 個の区間、部分木を 1 個の区間に直す。
    構築 O(N)。非再帰。セグ木などと組み合わせて使う（このファイル単体では値を持たない）。

    g: 隣接リスト（g[v] = 隣接頂点のリスト）
    hld = HLD(g, root=0)

    hld.pos[v]          : 頂点 v の列での位置（列の長さ N）
    hld.order[i]        : 列の i 番目の頂点
    hld.parent[v] / hld.depth[v] / hld.size[v] / hld.head[v]（v を含む heavy path の先頭）

    hld.lca(u, v) / hld.dist(u, v)
    hld.la(v, k)        : v から根方向に k 個進んだ頂点（無ければ -1）
    hld.jump(u, v, k)   : u→v パス上の k 番目（k=0 が u、無ければ -1）
    hld.is_ancestor(u, v): u が v の祖先か（u == v も True）

    hld.path(u, v, edge=False)
        u-v パスを表す半開区間 (l, r) のリスト（順不同）。可換な演算（和・min など）用。
    hld.path_ordered(u, v, edge=False)
        u から v へ進む順に並んだ (l, r, rev) のリスト。非可換な演算用。
        rev=True なら列の r-1, r-2, ..., l の順、rev=False なら l, l+1, ..., r-1 の順に通る。
    hld.subtree(v, edge=False)
        v の部分木を表す半開区間 (l, r)

    edge=True は「辺に値がある」場合。辺 (parent[c], c) の値を列の pos[c] に置く約束にすると、
    edge=True の区間はパス上（部分木内）の辺だけを含む（lca / v 自身の位置を除く）。

    例: 頂点に値、1点更新・パス和（SegTree は ds/segtree.py）
        seg = SegTree(op, e, [a[v] for v in hld.order])
        seg.set(hld.pos[v], x)
        s = 0
        for l, r in hld.path(u, v):
            s += seg.prod(l, r)
    例: 辺に重み
        辺 (u, v, w) について c = (深い方の頂点) として seg.set(hld.pos[c], w)
        for l, r in hld.path(u, v, edge=True): ...
    例: 非可換（u から v の順に合成）   seg は op(a, b)、seg_rev は op(b, a) で作った2本
        res = e
        for l, r, rev in hld.path_ordered(u, v):
            res = op(res, seg_rev.prod(l, r) if rev else seg.prod(l, r))
    例: 部分木
        l, r = hld.subtree(v); seg.prod(l, r)

    使用例:
    """

    def __init__(self, g, root=0):
        n = len(g)
        self.n = n
        self.root = root
        parent = [-1] * n
        depth = [-1] * n
        depth[root] = 0
        bfs = [root]
        for v in bfs:
            d = depth[v] + 1
            for to in g[v]:
                if depth[to] == -1:
                    depth[to] = d
                    parent[to] = v
                    bfs.append(to)
        size = [1] * n
        heavy = [-1] * n
        # 逆 BFS 順に部分木サイズと heavy child を決める
        for i in range(len(bfs) - 1, 0, -1):
            v = bfs[i]
            p = parent[v]
            size[p] += size[v]
            h = heavy[p]
            if h == -1 or size[v] > size[h]:
                heavy[p] = v
        # BFS 順に位置を割り当てる（heavy child を直後に置く = 行きがけ順になる）
        pos = [0] * n
        head = [root] * n
        for v in bfs:
            cur = pos[v] + 1
            h = heavy[v]
            if h == -1:
                continue
            pos[h] = cur
            head[h] = head[v]
            cur += size[h]
            p = parent[v]
            for to in g[v]:
                if to != p and to != h:
                    pos[to] = cur
                    head[to] = to
                    cur += size[to]
        order = [0] * n
        for v in bfs:
            order[pos[v]] = v
        self.parent = parent
        self.depth = depth
        self.size = size
        self.heavy = heavy
        self.pos = pos
        self.head = head
        self.order = order

    def lca(self, u, v):
        head = self.head
        parent = self.parent
        pos = self.pos
        while head[u] != head[v]:
            if pos[u] > pos[v]:
                u = parent[head[u]]
            else:
                v = parent[head[v]]
        return u if pos[u] < pos[v] else v

    def dist(self, u, v):
        depth = self.depth
        return depth[u] + depth[v] - 2 * depth[self.lca(u, v)]

    def la(self, v, k):
        if k > self.depth[v]:
            return -1
        head = self.head
        parent = self.parent
        pos = self.pos
        while True:
            h = head[v]
            d = pos[v] - pos[h]
            if k <= d:
                return self.order[pos[v] - k]
            k -= d + 1
            v = parent[h]

    def jump(self, u, v, k):
        depth = self.depth
        w = self.lca(u, v)
        du = depth[u] - depth[w]
        dv = depth[v] - depth[w]
        if k > du + dv:
            return -1
        if k <= du:
            return self.la(u, k)
        return self.la(v, du + dv - k)

    def is_ancestor(self, u, v):
        return self.pos[u] <= self.pos[v] < self.pos[u] + self.size[u]

    def subtree(self, v, edge=False):
        l = self.pos[v]
        return (l + 1 if edge else l), l + self.size[v]

    def path(self, u, v, edge=False):
        head = self.head
        parent = self.parent
        pos = self.pos
        res = []
        while head[u] != head[v]:
            if pos[u] > pos[v]:
                h = head[u]
                res.append((pos[h], pos[u] + 1))
                u = parent[h]
            else:
                h = head[v]
                res.append((pos[h], pos[v] + 1))
                v = parent[h]
        l = pos[u]
        r = pos[v]
        if l > r:
            l, r = r, l
        if edge:
            l += 1
        if l <= r:
            res.append((l, r + 1))
        return res

    def path_ordered(self, u, v, edge=False):
        head = self.head
        parent = self.parent
        pos = self.pos
        up = []    # u 側: 根方向へ登る区間（登る順）
        down = []  # v 側: 根方向へ登る区間（登る順 → 最後に逆順にする）
        while head[u] != head[v]:
            if pos[u] > pos[v]:
                h = head[u]
                up.append((pos[h], pos[u] + 1, True))
                u = parent[h]
            else:
                h = head[v]
                down.append((pos[h], pos[v] + 1, False))
                v = parent[h]
        e = 1 if edge else 0
        if pos[u] >= pos[v]:
            # v が lca。u から v へ登る
            if pos[v] + e <= pos[u]:
                up.append((pos[v] + e, pos[u] + 1, True))
        else:
            # u が lca。u から v へ降りる
            if pos[u] + e <= pos[v]:
                down.append((pos[u] + e, pos[v] + 1, False))
        down.reverse()
        return up + down
