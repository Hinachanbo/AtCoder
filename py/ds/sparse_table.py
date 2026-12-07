class SparseTable:
    """
    Sparse Table  0-indexed・半開区間
    構築 O(N log N)、クエリ O(1)。更新なし。
    op は冪等（op(x, x) == x）であること: min, max, gcd, and, or など

    st = SparseTable(a)          # 既定は min
    st = SparseTable(a, max)
    st.prod(l, r)                # op(a[l], ..., a[r-1])   l < r であること

    使用例:
    """

    def __init__(self, a, op=min):
        self.op = op
        n = len(a)
        self.n = n
        table = [list(a)]
        k = 1
        while 2 * k <= n:
            prev = table[-1]
            table.append([op(prev[i], prev[i + k]) for i in range(n - 2 * k + 1)])
            k *= 2
        self.table = table

    def prod(self, l, r):
        k = (r - l).bit_length() - 1
        t = self.table[k]
        return self.op(t[l], t[r - (1 << k)])


class DisjointSparseTable:
    """
    Disjoint Sparse Table  0-indexed・半開区間
    構築 O(N log N)、クエリ O(1)。更新なし。
    op は結合則さえ満たせばよい（冪等でなくてよい: 和、積、行列積など）

    st = DisjointSparseTable(a, op)
    st.prod(l, r)                # op(a[l], ..., a[r-1])   l < r であること
    """

    def __init__(self, a, op):
        self.op = op
        n = len(a)
        self.n = n
        table = [list(a)]
        w = 2
        while w < n:
            row = list(a)
            # 幅 2w のブロックごとに、中央 m から左右へ累積
            for m in range(w, n, 2 * w):
                for i in range(m - 2, m - w - 1, -1):
                    row[i] = op(a[i], row[i + 1])
                hi = min(m + w, n)
                for i in range(m + 1, hi):
                    row[i] = op(row[i - 1], a[i])
            table.append(row)
            w *= 2
        self.table = table

    def prod(self, l, r):
        r -= 1
        if l == r:
            return self.table[0][l]
        t = self.table[(l ^ r).bit_length() - 1]
        return self.op(t[l], t[r])
