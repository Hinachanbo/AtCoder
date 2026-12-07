class AuxiliaryTree:
    """
    補助木（Auxiliary Tree / Virtual Tree / 圧縮木）
    指定した頂点集合 vs と、それらの LCA だけを残して木を圧縮する。
    圧縮後の頂点数は高々 2|vs| - 1。「頂点集合のサイズの総和が小さい」クエリに使う。

    前計算 O(N)、build(vs) は O(K log K + K log N)（K = len(vs)）。非再帰。

    g: 隣接リスト（g[v] = 隣接頂点のリスト）
    aux = AuxiliaryTree(g, root=0)
    nodes, par = aux.build(vs)
      nodes  : 補助木の頂点（元の木の頂点番号）を行きがけ順に並べたもの。nodes[0] が補助木の根。
      par[i] : nodes[i] の補助木での親の「元の頂点番号」（根は -1）
      vs が空なら ([], [])。vs に重複があってもよい。
    補助木の辺 (par[i], nodes[i]) の長さは aux.depth[nodes[i]] - aux.depth[par[i]]。

    行きがけ順なので、nodes を逆順に見れば子→親の順（木DPがそのまま書ける）:
        nodes, par = aux.build(vs)
        for i in range(len(nodes) - 1, 0, -1):
            v, p = nodes[i], par[i]
            dp[p] += dp[v] ...          # dp は dict か、使い終わったら戻す配列で持つ
    子のリストが欲しいとき:
        idx = {v: i for i, v in enumerate(nodes)}  または 配列に書き込む

    aux.lca(u, v) / aux.depth[v] / aux.tin[v]（行きがけ順）も使える。

    使用例:
    """

    def __init__(self, g, root=0):
        n = len(g)
        self.n = n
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
        # HL分解で行きがけ順と LCA を用意する
        size = [1] * n
        heavy = [-1] * n
        for i in range(len(bfs) - 1, 0, -1):
            v = bfs[i]
            p = parent[v]
            size[p] += size[v]
            h = heavy[p]
            if h == -1 or size[v] > size[h]:
                heavy[p] = v
        tin = [0] * n
        head = [root] * n
        for v in bfs:
            cur = tin[v] + 1
            h = heavy[v]
            if h == -1:
                continue
            tin[h] = cur
            head[h] = head[v]
            cur += size[h]
            p = parent[v]
            for to in g[v]:
                if to != p and to != h:
                    tin[to] = cur
                    head[to] = to
                    cur += size[to]
        self.parent = parent
        self.depth = depth
        self.size = size
        self.tin = tin
        self.head = head

    def lca(self, u, v):
        head = self.head
        parent = self.parent
        tin = self.tin
        while head[u] != head[v]:
            if tin[u] > tin[v]:
                u = parent[head[u]]
            else:
                v = parent[head[v]]
        return u if tin[u] < tin[v] else v

    def build(self, vs):
        if not vs:
            return [], []
        tin = self.tin
        size = self.size
        lca = self.lca
        vs = sorted(set(vs), key=tin.__getitem__)
        # 行きがけ順で隣り合う頂点の LCA を加える
        ext = vs[:]
        for i in range(len(vs) - 1):
            ext.append(lca(vs[i], vs[i + 1]))
        nodes = sorted(set(ext), key=tin.__getitem__)
        par = [-1] * len(nodes)
        stack = []
        for i, v in enumerate(nodes):
            t = tin[v]
            # v を部分木に含まない頂点を取り除く
            while stack:
                u = stack[-1]
                if tin[u] + size[u] > t:
                    par[i] = u
                    break
                stack.pop()
            stack.append(v)
        return nodes, par
