class LCA:
    """
    最小共通祖先（ダブリング）
    構築 O(N log N)、各クエリ O(log N)。非再帰。

    g: 隣接リスト（g[v] = v に隣接する頂点のリスト）。根付き木として root から辿る。
       root から到達できない頂点は depth = -1 のまま（クエリに使わないこと）。

    t = LCA(g, root=0)
    t.lca(u, v)        # 最小共通祖先
    t.dist(u, v)       # u-v 間の辺数
    t.la(v, k)         # v から根方向に k 個進んだ頂点（根を越えるなら -1）
    t.jump(u, v, k)    # u から v へのパス上で k 番目の頂点（k=0 が u。パス長を越えるなら -1）
    t.is_on_path(u, v, x)  # x が u-v パス上にあるか
    t.depth[v]         # 根からの辺数
    t.parent[v]        # 親（根は -1）

    重み付きの距離が欲しいときは、根からの距離 wd[v] を別に求めて
      wd[u] + wd[v] - 2 * wd[t.lca(u, v)]

    使用例:
    """

    def __init__(self, g, root=0):
        n = len(g)
        self.n = n
        self.root = root
        parent = [-1] * n
        depth = [-1] * n
        depth[root] = 0
        order = [root]
        for v in order:
            d = depth[v] + 1
            for to in g[v]:
                if depth[to] == -1:
                    depth[to] = d
                    parent[to] = v
                    order.append(to)
        self.parent = parent
        self.depth = depth
        self.order = order
        # up[k][v] = v の 2^k 個上（根を越えたら根に留まる）
        up0 = parent[:]
        up0[root] = root
        for v in range(n):
            if up0[v] == -1:
                up0[v] = v
        up = [up0]
        log = max(1, max(depth).bit_length())
        for _ in range(log - 1):
            prev = up[-1]
            up.append([prev[prev[v]] for v in range(n)])
        self.up = up
        self.log = log

    def la(self, v, k):
        if k > self.depth[v]:
            return -1
        up = self.up
        i = 0
        while k:
            if k & 1:
                v = up[i][v]
            k >>= 1
            i += 1
        return v

    def lca(self, u, v):
        depth = self.depth
        up = self.up
        if depth[u] < depth[v]:
            u, v = v, u
        k = depth[u] - depth[v]
        i = 0
        while k:
            if k & 1:
                u = up[i][u]
            k >>= 1
            i += 1
        if u == v:
            return u
        for i in range(self.log - 1, -1, -1):
            t = up[i]
            if t[u] != t[v]:
                u = t[u]
                v = t[v]
        return up[0][u]

    def dist(self, u, v):
        depth = self.depth
        return depth[u] + depth[v] - 2 * depth[self.lca(u, v)]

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

    def is_on_path(self, u, v, x):
        return self.dist(u, x) + self.dist(x, v) == self.dist(u, v)
