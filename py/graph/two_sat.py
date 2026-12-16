class TwoSAT:
    """
    2-SAT  O(N + M)
    (x_i = f) ∨ (x_j = g) という形の条件をすべて満たす真偽値の割り当てを求める。

    ts = TwoSAT(n)
    ts.add_clause(i, f, j, g)   # (x_i == f) or (x_j == g)
    ts.set_value(i, f)          # x_i == f を強制
    ts.add_implies(i, f, j, g)  # (x_i == f) ならば (x_j == g)
    ts.add_xor(i, j) / ts.add_eq(i, j)   # x_i != x_j / x_i == x_j
    ts.satisfiable()            # 充足可能か
    ts.answer                   # satisfiable() が True のとき、割り当ての一例（bool のリスト）

    使用例:
    ABC210 F- Coprime Solitaire https://atcoder.jp/contests/abc210/submissions/81417496
    「どれか1つ」という条件を累積条件のような補助ノードを作って密な状態を解決する
    """

    def __init__(self, n):
        self.n = n
        self.answer = [False] * n
        # 頂点 2*i が「x_i = True」、2*i+1 が「x_i = False」
        self.adj = [[] for _ in range(2 * n)]

    def add_clause(self, i, f, j, g):
        a = 2 * i + (0 if f else 1)
        b = 2 * j + (0 if g else 1)
        # ¬a -> b, ¬b -> a
        self.adj[a ^ 1].append(b)
        self.adj[b ^ 1].append(a)

    def set_value(self, i, f):
        self.add_clause(i, f, i, f)

    def add_implies(self, i, f, j, g):
        self.add_clause(i, not f, j, g)

    def add_xor(self, i, j):
        self.add_clause(i, True, j, True)
        self.add_clause(i, False, j, False)

    def add_eq(self, i, j):
        self.add_clause(i, True, j, False)
        self.add_clause(i, False, j, True)

    def satisfiable(self):
        comp = self._scc()
        answer = self.answer
        for i in range(self.n):
            if comp[2 * i] == comp[2 * i + 1]:
                return False
            # トポロジカル順で後ろにある方を真にする
            answer[i] = comp[2 * i] > comp[2 * i + 1]
        return True

    def _scc(self):
        # Tarjan（非再帰）。comp はトポロジカル順の成分番号
        adj = self.adj
        n = 2 * self.n
        now = 0
        k = 0
        visited = []
        low = [0] * n
        order = [-1] * n
        comp = [0] * n
        it = [0] * n
        for s in range(n):
            if order[s] != -1:
                continue
            order[s] = low[s] = now
            now += 1
            visited.append(s)
            stack = [s]
            while stack:
                v = stack[-1]
                av = adj[v]
                if it[v] < len(av):
                    to = av[it[v]]
                    it[v] += 1
                    if order[to] == -1:
                        order[to] = low[to] = now
                        now += 1
                        visited.append(to)
                        stack.append(to)
                    elif order[to] < low[v]:
                        low[v] = order[to]
                else:
                    stack.pop()
                    if low[v] == order[v]:
                        while True:
                            u = visited.pop()
                            order[u] = n
                            comp[u] = k
                            if u == v:
                                break
                        k += 1
                    if stack:
                        p = stack[-1]
                        if low[v] < low[p]:
                            low[p] = low[v]
        for v in range(n):
            comp[v] = k - 1 - comp[v]
        return comp
