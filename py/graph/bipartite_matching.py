class BipartiteMatching:
    """
    二部グラフの最大マッチング（Hopcroft-Karp、非再帰）  O(E √V)

    bm = BipartiteMatching(L, R)     # 左側 L 頂点、右側 R 頂点（それぞれ 0-indexed）
    bm.add_edge(l, r)
    bm.solve()                       # 最大マッチングのサイズ
    bm.match_l[l]                    # 左の l の相手（いなければ -1）
    bm.match_r[r]                    # 右の r の相手（いなければ -1）
    bm.matching()                    # [(l, r), ...]
    bm.min_vertex_cover()            # 最小頂点被覆 (左の頂点リスト, 右の頂点リスト)。solve の後に呼ぶ
    bm.max_independent_set()         # 最大独立集合 (左の頂点リスト, 右の頂点リスト)。solve の後に呼ぶ

    二部グラフでは |最大マッチング| = |最小頂点被覆| = L + R - |最大独立集合|
    孤立点が無ければ |最小辺被覆| = L + R - |最大マッチング|

    使用例:
    """

    def __init__(self, L, R):
        self.L = L
        self.R = R
        self.g = [[] for _ in range(L)]
        self.match_l = [-1] * L
        self.match_r = [-1] * R

    def add_edge(self, l, r):
        self.g[l].append(r)

    def solve(self):
        L = self.L
        g = self.g
        ml = self.match_l
        mr = self.match_r
        res = sum(1 for x in ml if x != -1)
        while True:
            # BFS: 未マッチの左頂点からの交互路の層を作る
            dist = [-1] * L
            que = [l for l in range(L) if ml[l] == -1]
            for l in que:
                dist[l] = 0
            reachable = False
            for l in que:  # 走査中に末尾へ追加
                d = dist[l] + 1
                for r in g[l]:
                    l2 = mr[r]
                    if l2 == -1:
                        reachable = True
                    elif dist[l2] == -1:
                        dist[l2] = d
                        que.append(l2)
            if not reachable:
                break
            # DFS: 層に沿った増加路を極大に取る
            it = [0] * L
            for s in range(L):
                if ml[s] != -1:
                    continue
                stack = [s]
                while stack:
                    v = stack[-1]
                    gv = g[v]
                    if it[v] < len(gv):
                        r = gv[it[v]]
                        it[v] += 1
                        l2 = mr[r]
                        if l2 == -1:
                            # 増加路発見。スタック上の各頂点が直前に選んだ辺でマッチし直す
                            for u in stack:
                                ru = g[u][it[u] - 1]
                                ml[u] = ru
                                mr[ru] = u
                            res += 1
                            break
                        if dist[l2] == dist[v] + 1:
                            stack.append(l2)
                    else:
                        stack.pop()
        return res

    def matching(self):
        return [(l, r) for l, r in enumerate(self.match_l) if r != -1]

    def _alternating_reach(self):
        # 未マッチの左頂点から交互路（左->右は非マッチ辺、右->左はマッチ辺）で到達できる頂点
        L = self.L
        g = self.g
        ml = self.match_l
        mr = self.match_r
        vis_l = [False] * L
        vis_r = [False] * self.R
        stack = [l for l in range(L) if ml[l] == -1]
        for l in stack:
            vis_l[l] = True
        while stack:
            l = stack.pop()
            for r in g[l]:
                if vis_r[r]:
                    continue
                vis_r[r] = True
                l2 = mr[r]
                if l2 != -1 and not vis_l[l2]:
                    vis_l[l2] = True
                    stack.append(l2)
        return vis_l, vis_r

    def min_vertex_cover(self):
        vis_l, vis_r = self._alternating_reach()
        return ([l for l in range(self.L) if not vis_l[l]],
                [r for r in range(self.R) if vis_r[r]])

    def max_independent_set(self):
        vis_l, vis_r = self._alternating_reach()
        return ([l for l in range(self.L) if vis_l[l]],
                [r for r in range(self.R) if not vis_r[r]])
