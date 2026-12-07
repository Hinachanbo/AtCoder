from heapq import heappop, heappush


class MinCostFlow:
    """
    最小費用流（最短路反復法 / ポテンシャル付き Dijkstra）  O(F (V + E) log V)
    F は流量。負のコストの辺があってもよい（ただし負閉路は不可）。

    mcf = MinCostFlow(n)
    i = mcf.add_edge(u, v, cap, cost)   # 有向辺 u -> v。辺番号を返す
    mcf.flow(s, t)                      # (最大流量, そのときの最小コスト)
    mcf.flow(s, t, limit)               # 流量 limit まで流したときの (流量, 最小コスト)
    mcf.slope(s, t, limit)              # 流量 -> 最小コスト の折れ線の頂点列 [(流量, コスト), ...]
                                        #   先頭は (0, 0)。下に凸。流量 f のコストは線形補間で求まる
    mcf.get_edge(i)                     # (u, v, 容量, 流量, コスト)
    mcf.edges()

    負辺があるときは最初に Bellman-Ford O(VE) でポテンシャルを求める。
    「ちょうど流量 F」が必要なら flow(s, t, F) の戻り値の流量が F かを確認する。

    使用例:
    """

    def __init__(self, n):
        self.n = n
        self.g = [[] for _ in range(n)]
        self.to = []
        self.cap = []
        self.cost = []
        self.has_negative = False

    def add_edge(self, u, v, cap, cost):
        m = len(self.to)
        self.to.append(v)
        self.cap.append(cap)
        self.cost.append(cost)
        self.g[u].append(m)
        self.to.append(u)
        self.cap.append(0)
        self.cost.append(-cost)
        self.g[v].append(m + 1)
        if cost < 0:
            self.has_negative = True
        return m >> 1

    def get_edge(self, i):
        e = 2 * i
        return (self.to[e ^ 1], self.to[e], self.cap[e] + self.cap[e ^ 1],
                self.cap[e ^ 1], self.cost[e])

    def edges(self):
        return [self.get_edge(i) for i in range(len(self.to) >> 1)]

    def flow(self, s, t, limit=1 << 62):
        return self.slope(s, t, limit)[-1]

    def slope(self, s, t, limit=1 << 62):
        n = self.n
        g = self.g
        to = self.to
        cap = self.cap
        cost = self.cost
        INF = 1 << 62
        h = [0] * n  # ポテンシャル
        if self.has_negative:
            # 残余容量のある辺だけで Bellman-Ford
            dist = [INF] * n
            dist[s] = 0
            for _ in range(n):
                updated = False
                for v in range(n):
                    dv = dist[v]
                    if dv == INF:
                        continue
                    for e in g[v]:
                        if cap[e] and dv + cost[e] < dist[to[e]]:
                            dist[to[e]] = dv + cost[e]
                            updated = True
                if not updated:
                    break
            for v in range(n):
                if dist[v] != INF:
                    h[v] = dist[v]
        flow = 0
        total = 0
        prev_cost_per_flow = None
        result = [(0, 0)]
        prev_e = [-1] * n
        while flow < limit:
            dist = [INF] * n
            dist[s] = 0
            hq = [(0, s)]
            while hq:
                d, v = heappop(hq)
                if dist[v] < d:
                    continue
                hv = h[v]
                for e in g[v]:
                    if cap[e]:
                        w = to[e]
                        nd = d + cost[e] + hv - h[w]
                        if nd < dist[w]:
                            dist[w] = nd
                            prev_e[w] = e
                            heappush(hq, (nd, w))
            if dist[t] == INF:
                break
            # s から到達可能な頂点集合は増えないので、到達できた頂点だけ更新すればよい
            for v in range(n):
                if dist[v] != INF:
                    h[v] += dist[v]
            f = limit - flow
            v = t
            while v != s:
                e = prev_e[v]
                if cap[e] < f:
                    f = cap[e]
                v = to[e ^ 1]
            v = t
            while v != s:
                e = prev_e[v]
                cap[e] -= f
                cap[e ^ 1] += f
                v = to[e ^ 1]
            d = h[t] - h[s]
            flow += f
            total += f * d
            if prev_cost_per_flow == d:
                result.pop()  # 傾きが同じなら直前の頂点は不要
            result.append((flow, total))
            prev_cost_per_flow = d
        return result
