from collections import deque


class MaxFlow:
    """
    最大流（Dinic 法、非再帰）  O(V^2 E)  ※実際はずっと速い。二部マッチングなら O(E √V)

    mf = MaxFlow(n)
    i = mf.add_edge(u, v, cap)     # 有向辺 u -> v（容量 cap）。辺番号を返す
    mf.flow(s, t)                  # s から t への最大流
    mf.flow(s, t, limit)           # 流量 limit まで流す
    mf.get_edge(i)                 # (u, v, 容量, 流量)
    mf.edges()                     # 全辺の (u, v, 容量, 流量)
    mf.change_edge(i, cap, flow)   # 辺 i の容量と流量を変更
    mf.min_cut(s)                  # flow の後に呼ぶ。残余グラフで s から到達可能かの bool リスト
                                   #   True 側 -> False 側 の辺が最小カット

    無向辺は add_edge(u, v, c) と add_edge(v, u, c) の2本を張る。

    使用例:
    """

    def __init__(self, n):
        self.n = n
        self.g = [[] for _ in range(n)]  # g[v] = v から出る辺（内部番号）
        # 内部辺 2i が順辺、2i+1 が逆辺。cap は残余容量
        self.to = []
        self.cap = []

    def add_edge(self, u, v, cap):
        m = len(self.to)
        self.to.append(v)
        self.cap.append(cap)
        self.g[u].append(m)
        self.to.append(u)
        self.cap.append(0)
        self.g[v].append(m + 1)
        return m >> 1

    def get_edge(self, i):
        e = 2 * i
        return self.to[e ^ 1], self.to[e], self.cap[e] + self.cap[e ^ 1], self.cap[e ^ 1]

    def edges(self):
        return [self.get_edge(i) for i in range(len(self.to) >> 1)]

    def change_edge(self, i, cap, flow):
        e = 2 * i
        self.cap[e] = cap - flow
        self.cap[e ^ 1] = flow

    def flow(self, s, t, limit=1 << 62):
        n = self.n
        g = self.g
        to = self.to
        cap = self.cap
        flow = 0
        while flow < limit:
            # BFS でレベルグラフを作る
            level = [-1] * n
            level[s] = 0
            que = deque([s])
            while que:
                v = que.popleft()
                lv = level[v] + 1
                for e in g[v]:
                    if cap[e] and level[to[e]] < 0:
                        w = to[e]
                        level[w] = lv
                        if w == t:
                            que.clear()
                            break
                        que.append(w)
            if level[t] < 0:
                break
            # DFS（current-arc 付き）で増加路を1本ずつ流す
            it = [0] * n
            path = []
            v = s
            while flow < limit:
                if v == t:
                    f = limit - flow
                    for e in path:
                        if cap[e] < f:
                            f = cap[e]
                    for e in path:
                        cap[e] -= f
                        cap[e ^ 1] += f
                    flow += f
                    path = []
                    v = s
                    continue
                gv = g[v]
                lv = level[v] + 1
                i = it[v]
                found = -1
                while i < len(gv):
                    e = gv[i]
                    if cap[e] and level[to[e]] == lv:
                        found = e
                        break
                    i += 1
                it[v] = i
                if found >= 0:
                    path.append(found)
                    v = to[found]
                else:
                    if not path:
                        break
                    # 行き止まり。1つ戻って、その辺は二度と使わない
                    e = path.pop()
                    v = to[e ^ 1]
                    it[v] += 1
        return flow

    def min_cut(self, s):
        g = self.g
        to = self.to
        cap = self.cap
        visited = [False] * self.n
        visited[s] = True
        stack = [s]
        while stack:
            v = stack.pop()
            for e in g[v]:
                if cap[e] and not visited[to[e]]:
                    visited[to[e]] = True
                    stack.append(to[e])
        return visited
