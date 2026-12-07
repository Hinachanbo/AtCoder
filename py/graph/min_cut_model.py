"""
最小カットのモデル化ラッパ（Dinic 内蔵）

ProjectSelection      燃やす埋める問題（各変数を 0 / 1 に振り分けてコスト最小化・利得最大化）
MaxFlowLowerBound     流量下限付きの最大流・循環流

使用例:
"""

INF = 1 << 60


class _Dinic:
    # 内部用の最大流（Dinic、非再帰）。辺 e の逆辺は e ^ 1
    def __init__(self, n):
        self.n = n
        self.g = [[] for _ in range(n)]
        self.to = []
        self.cap = []

    def add_vertex(self):
        self.g.append([])
        self.n += 1
        return self.n - 1

    def add_edge(self, u, v, c):
        e = len(self.to)
        self.g[u].append(e)
        self.to.append(v)
        self.cap.append(c)
        self.g[v].append(e + 1)
        self.to.append(u)
        self.cap.append(0)
        return e

    def flow(self, s, t):
        n = self.n
        g = self.g
        to = self.to
        cap = self.cap
        total = 0
        while True:
            level = [-1] * n
            level[s] = 0
            que = [s]
            for v in que:
                lv = level[v] + 1
                for e in g[v]:
                    u = to[e]
                    if cap[e] > 0 and level[u] < 0:
                        level[u] = lv
                        que.append(u)
            if level[t] < 0:
                return total
            it = [0] * n
            while True:
                path = []
                v = s
                while v != t:
                    gv = g[v]
                    i = it[v]
                    m = len(gv)
                    lv = level[v] + 1
                    while i < m:
                        e = gv[i]
                        if cap[e] > 0 and level[to[e]] == lv:
                            break
                        i += 1
                    it[v] = i
                    if i == m:
                        # 行き止まり。1 つ戻る
                        if not path:
                            break
                        level[v] = -1
                        e = path.pop()
                        v = to[e ^ 1]
                        it[v] += 1
                    else:
                        path.append(gv[i])
                        v = to[gv[i]]
                if v != t:
                    break
                f = INF
                for e in path:
                    if cap[e] < f:
                        f = cap[e]
                for e in path:
                    cap[e] -= f
                    cap[e ^ 1] += f
                total += f

    def reachable(self, s):
        # 残余グラフで s から到達できる頂点（最小カットの s 側）
        seen = [False] * self.n
        seen[s] = True
        que = [s]
        to = self.to
        cap = self.cap
        for v in que:
            for e in self.g[v]:
                if cap[e] > 0 and not seen[to[e]]:
                    seen[to[e]] = True
                    que.append(to[e])
        return seen


class ProjectSelection:
    """
    燃やす埋める問題（Project Selection Problem）
    n 個の変数 x_0 .. x_{n-1} にそれぞれ 0 か 1 を割り当て、コストの総和を最小化（= 利得の総和を最大化）する。
    最小カットに帰着する。計算量は Dinic の O(V^2 E)（実際はずっと速い）

    ps = ProjectSelection(n)
    ps.add_cost(i, c0, c1)        # x_i = 0 ならコスト c0、x_i = 1 ならコスト c1（負でもよい）
    ps.add_gain(i, g0, g1)        # x_i = 0 なら利得 g0、x_i = 1 なら利得 g1（負でもよい）
    ps.add_penalty(i, j, c)       # x_i = 1 かつ x_j = 0 ならコスト c（c >= 0）
    ps.add_penalty_diff(i, j, c)  # x_i != x_j ならコスト c（c >= 0）
    ps.add_gain_all(vs, b, g)     # vs の変数がすべて b (0 or 1) なら利得 g（g >= 0）
    ps.forbid(i, j)               # 「x_i = 1 かつ x_j = 0」を禁止（コスト INF）
    ps.min_cost()                 # コスト総和の最小値（禁止条件を満たせないときは INF 以上の値になる）
    ps.max_gain()                 # 利得総和の最大値 = -min_cost()
    ps.assignment()               # 最適解の 1 つ（0/1 のリスト）。min_cost() / max_gain() の後に呼ぶ

    表現できない条件:
      「x_i = 1 かつ x_j = 1 ならコスト」「x_i != x_j なら利得」などは、そのままでは最小カットにならない。
      二部グラフ的な構造があるなら、片側の変数の 0/1 の意味を反転させて add_penalty の形に直す。

    内部の対応: x_i = 1 ⇔ 頂点 i が始点側、x_i = 0 ⇔ 終点側
    """

    def __init__(self, n):
        self.n = n
        self.s = n
        self.t = n + 1
        self.mf = _Dinic(n + 2)
        self.offset = 0
        self.c0 = [0] * n
        self.c1 = [0] * n
        self.res = None
        self.side = None

    def add_cost(self, i, c0, c1):
        self.c0[i] += c0
        self.c1[i] += c1

    def add_gain(self, i, g0, g1):
        self.c0[i] -= g0
        self.c1[i] -= g1

    def add_penalty(self, i, j, c):
        if c > 0:
            self.mf.add_edge(i, j, c)

    def add_penalty_diff(self, i, j, c):
        if c > 0:
            self.mf.add_edge(i, j, c)
            self.mf.add_edge(j, i, c)

    def forbid(self, i, j):
        self.mf.add_edge(i, j, INF)

    def add_gain_all(self, vs, b, g):
        if g <= 0:
            return
        # 先に利得 g をもらっておき、条件を満たせなければ g を失う（補助頂点 w を使う）
        self.offset -= g
        mf = self.mf
        w = mf.add_vertex()
        if b == 1:
            mf.add_edge(self.s, w, g)
            for v in vs:
                mf.add_edge(w, v, INF)
        else:
            mf.add_edge(w, self.t, g)
            for v in vs:
                mf.add_edge(v, w, INF)

    def min_cost(self):
        if self.res is None:
            mf = self.mf
            s = self.s
            t = self.t
            off = self.offset
            for i in range(self.n):
                c0 = self.c0[i]
                c1 = self.c1[i]
                m = c0 if c0 < c1 else c1
                off += m
                if c0 > m:
                    # x_i = 0（終点側）のとき切られる
                    mf.add_edge(s, i, c0 - m)
                if c1 > m:
                    # x_i = 1（始点側）のとき切られる
                    mf.add_edge(i, t, c1 - m)
            self.res = off + mf.flow(s, t)
            self.side = mf.reachable(s)
        return self.res

    def max_gain(self):
        return -self.min_cost()

    def assignment(self):
        self.min_cost()
        side = self.side
        return [1 if side[i] else 0 for i in range(self.n)]


class MaxFlowLowerBound:
    """
    流量下限付きの最大流
    各辺に「流量は lower 以上 upper 以下」という制約を付けられる。

    g = MaxFlowLowerBound(n)
    e = g.add_edge(u, v, lower, upper)   # 辺番号（0, 1, 2, ...）を返す
    g.max_flow(s, t)                     # s から t への最大流量。制約を満たす流れが無ければ -1
    g.feasible_circulation()             # 始点・終点なしで、全頂点で流量保存を満たす流れ（循環流）があるか
    g.edge_flow(e)                       # 辺 e に流れている量（max_flow / feasible_circulation が成功した後）

    max_flow と feasible_circulation は、1 つのインスタンスにつきどちらか 1 回だけ呼べる。
    「最小流」を求めたいときは、t → s に十分大きい容量の辺を張って feasible_circulation を使い、
    二分探索する（または t → s の辺の流量を見る）。
    """

    def __init__(self, n):
        self.n = n
        self.mf = _Dinic(n + 2)
        self.ss = n
        self.tt = n + 1
        # ex[v] = (v に入る下限の合計) - (v から出る下限の合計)
        self.ex = [0] * n
        self.lower = []
        self.eid = []

    def add_edge(self, u, v, lower, upper):
        e = self.mf.add_edge(u, v, upper - lower)
        self.ex[v] += lower
        self.ex[u] -= lower
        self.lower.append(lower)
        self.eid.append(e)
        return len(self.eid) - 1

    def _satisfy(self):
        # 下限の分を仮想の始点・終点で流しきれるか
        mf = self.mf
        need = 0
        for v in range(self.n):
            x = self.ex[v]
            if x > 0:
                mf.add_edge(self.ss, v, x)
                need += x
            elif x < 0:
                mf.add_edge(v, self.tt, -x)
        return mf.flow(self.ss, self.tt) == need

    def feasible_circulation(self):
        return self._satisfy()

    def max_flow(self, s, t):
        mf = self.mf
        back = mf.add_edge(t, s, INF)
        if not self._satisfy():
            return -1
        # t → s の辺に流れた量が、いまの s-t 流量
        base = mf.cap[back ^ 1]
        mf.cap[back] = 0
        mf.cap[back ^ 1] = 0
        return base + mf.flow(s, t)

    def edge_flow(self, e):
        return self.lower[e] + self.mf.cap[self.eid[e] ^ 1]
