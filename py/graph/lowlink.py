class LowLink:
    """
    LowLink（橋・関節点・二辺連結成分・二重頂点連結成分 / Block-Cut Tree）  O(N + M)
    無向グラフ。多重辺・自己ループがあってもよい。非連結でもよい。非再帰。

    ll = LowLink(n, edges)            # edges = [(u, v), ...]
    ll.bridges                        # 橋である辺の番号のリスト
    ll.is_bridge[i]                   # 辺 i が橋か
    ll.articulations                  # 関節点のリスト
    ll.is_articulation[v]
    ll.ord[v], ll.low[v]              # DFS の行きがけ順と lowlink

    k, comp = ll.two_edge_connected_components()
        # 二辺連結成分分解。comp[v] = 成分番号。橋を辺とすると成分を頂点とする森になる
    blocks = ll.biconnected_components()
        # 二重頂点連結成分（ブロック）ごとの頂点リスト。孤立点は単独で1ブロック
    k, tree = ll.block_cut_tree()
        # Block-Cut Tree。頂点 0..n-1 が元の頂点、n..n+k-1 がブロック。
        # tree は長さ n+k の隣接リスト（ブロック b と、b に含まれる頂点を結ぶ）
        # 元の頂点 v が関節点 ⇔ len(tree[v]) >= 2

    使用例:
    """

    def __init__(self, n, edges):
        self.n = n
        self.edges = edges
        m = len(edges)
        # adj[v] = この頂点に接続する辺番号。相手は u ^ v ^ 自分 で求める
        adj = [[] for _ in range(n)]
        ex = [0] * m
        for i, (u, v) in enumerate(edges):
            adj[u].append(i)
            if u != v:
                adj[v].append(i)
            ex[i] = u ^ v
        self.adj = adj
        self.ex = ex
        order = [-1] * n
        low = [0] * n
        is_bridge = [False] * m
        is_art = [False] * n
        blocks = []
        pe = [-1] * n  # 親への辺番号
        it = [0] * n
        now = 0
        for s in range(n):
            if order[s] != -1:
                continue
            order[s] = low[s] = now
            now += 1
            stack = [s]
            vstack = [s]
            root_children = 0
            while stack:
                v = stack[-1]
                av = adj[v]
                if it[v] < len(av):
                    e = av[it[v]]
                    it[v] += 1
                    if e == pe[v]:
                        continue
                    to = ex[e] ^ v
                    if order[to] == -1:
                        order[to] = low[to] = now
                        now += 1
                        pe[to] = e
                        stack.append(to)
                        vstack.append(to)
                    elif order[to] < low[v]:
                        low[v] = order[to]
                else:
                    stack.pop()
                    if not stack:
                        break
                    p = stack[-1]
                    if low[v] < low[p]:
                        low[p] = low[v]
                    if low[v] > order[p]:
                        is_bridge[pe[v]] = True
                    if low[v] >= order[p]:
                        # p を切ると v の部分木が離れる -> ここで1ブロック確定
                        if p == s:
                            root_children += 1
                        else:
                            is_art[p] = True
                        block = [p]
                        while True:
                            u = vstack.pop()
                            block.append(u)
                            if u == v:
                                break
                        blocks.append(block)
            if root_children >= 2:
                is_art[s] = True
            if root_children == 0:
                blocks.append([s])  # 孤立点
        self.ord = order
        self.low = low
        self.is_bridge = is_bridge
        self.is_articulation = is_art
        self.bridges = [i for i in range(m) if is_bridge[i]]
        self.articulations = [v for v in range(n) if is_art[v]]
        self._blocks = blocks

    def two_edge_connected_components(self):
        n = self.n
        adj = self.adj
        ex = self.ex
        is_bridge = self.is_bridge
        comp = [-1] * n
        k = 0
        for s in range(n):
            if comp[s] != -1:
                continue
            comp[s] = k
            stack = [s]
            while stack:
                v = stack.pop()
                for e in adj[v]:
                    if is_bridge[e]:
                        continue
                    to = ex[e] ^ v
                    if comp[to] == -1:
                        comp[to] = k
                        stack.append(to)
            k += 1
        return k, comp

    def biconnected_components(self):
        return self._blocks

    def block_cut_tree(self):
        n = self.n
        blocks = self._blocks
        k = len(blocks)
        tree = [[] for _ in range(n + k)]
        for i, block in enumerate(blocks):
            b = n + i
            for v in block:
                tree[b].append(v)
                tree[v].append(b)
        return k, tree
