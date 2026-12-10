class EulerTour:
    """
    オイラーツアー（木を列に直して、部分木クエリ・パスクエリを列のクエリにする）
    構築 O(N)。非再帰。

    g: 隣接リスト（g[v] = 隣接頂点のリスト）
    et = EulerTour(g, root=0)

    ■ 部分木クエリ（長さ N の列）
      et.tin[v], et.tout[v] : v の部分木 = 列の [tin[v], tout[v])    （tin[v] が v 自身の位置）
      et.order[i]           : 列の i 番目にある頂点（行きがけ順）
      → 頂点 v の値を列の tin[v] に置けば、
         「部分木の和」= 区間 [tin[v], tout[v]) の和、「部分木に一様加算」= 区間加算
      et.to_seq(a)          : 頂点の値の配列 a を列の順に並べ替えたもの

    ■ 根からのパスクエリ（長さ 2N の列）
      et.down[v], et.up[v]  : v に入った時刻・出た時刻（0 <= down[v] < up[v] < 2N）
      → 列の down[v] に +x、up[v] に -x を置くと、
         「根から v までのパス上の頂点の値の和」= 区間 [0, down[v] + 1) の和
         u-v パスの和 = S(u) + S(v) - 2 * S(lca) + (lca の値)
         （辺の値は子側の頂点に持たせ、根の値を 0 にする。その場合 lca の値は足さない）

    et.depth[v] / et.parent[v]（根は -1）
    et.is_ancestor(u, v)    # u が v の祖先か（u == v も True）
    et.subtree_size(v)

    使用例:
    頂点 u の部分木のうち、深さ（根からの距離）が D の頂点の個数を答える
    Wavelet Matrixをオイラーツアー順に並べた深さ et.to_seq(et.depth) で構築し、rank(tin[u], tout[u], D)
    ABC202-E Count Descendants https://atcoder.jp/contests/abc202/submissions/81382755
    """

    def __init__(self, g, root=0):
        n = len(g)
        self.n = n
        self.root = root
        parent = [-1] * n
        depth = [0] * n
        tin = [-1] * n
        tout = [0] * n
        down = [0] * n
        up = [0] * n
        order = []
        ptr = [0] * n
        t = 0
        tin[root] = 0
        down[root] = 0
        order.append(root)
        t = 1
        stack = [root]
        while stack:
            v = stack[-1]
            gv = g[v]
            i = ptr[v]
            if i < len(gv):
                ptr[v] = i + 1
                to = gv[i]
                if to == parent[v] or tin[to] != -1:
                    continue
                parent[to] = v
                depth[to] = depth[v] + 1
                tin[to] = len(order)
                order.append(to)
                down[to] = t
                t += 1
                stack.append(to)
            else:
                stack.pop()
                tout[v] = len(order)
                up[v] = t
                t += 1
        self.parent = parent
        self.depth = depth
        self.tin = tin
        self.tout = tout
        self.down = down
        self.up = up
        self.order = order

    def is_ancestor(self, u, v):
        return self.tin[u] <= self.tin[v] < self.tout[u]

    def subtree_size(self, v):
        return self.tout[v] - self.tin[v]

    def to_seq(self, a):
        return [a[v] for v in self.order]
