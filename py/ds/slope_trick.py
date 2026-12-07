from heapq import heappush, heappushpop


class SlopeTrick:
    """
    Slope Trick
    「傾きが整数の区分線形な凸関数 f」を、傾きが変わる点の多重集合で管理する。
    追加系 O(log N)、それ以外 O(1)

    st = SlopeTrick()            # f(x) = 0
    st.query()                   # (min f, 最小値をとる x の左端, 右端)  端が無限なら ∓INF
    st.add_const(a)              # f(x) += a
    st.add_x_minus_a(a)          # f(x) += max(x - a, 0)
    st.add_a_minus_x(a)          # f(x) += max(a - x, 0)
    st.add_abs(a)                # f(x) += |x - a|
    st.clear_right()             # f(x) = min_{y <= x} f(y)   （右側を平らにする）
    st.clear_left()              # f(x) = min_{y >= x} f(y)   （左側を平らにする）
    st.shift(a, b)               # f(x) = min_{x-b <= y <= x-a} f(y)   （a <= b）
    st.shift(a)                  # f(x) = f(x - a)                      （平行移動）
    st.eval(x)                   # f(x) を求める  O(N)

    使用例:
    """

    INF = 1 << 62

    def __init__(self):
        self.min_f = 0
        # L: 最小点より左の折れ点（最大ヒープ。符号反転して持つ）  実際の値 = -L[i] + add_l
        # R: 最小点より右の折れ点（最小ヒープ）                    実際の値 =  R[i] + add_r
        self.L = []
        self.R = []
        self.add_l = 0
        self.add_r = 0

    def query(self):
        l = -self.L[0] + self.add_l if self.L else -self.INF
        r = self.R[0] + self.add_r if self.R else self.INF
        return self.min_f, l, r

    def add_const(self, a):
        self.min_f += a

    def add_x_minus_a(self, a):
        L = self.L
        if L:
            l0 = -L[0] + self.add_l
            if l0 > a:
                self.min_f += l0 - a
        # a を L に入れ、L の最大を R に移す
        v = -heappushpop(L, -(a - self.add_l)) + self.add_l
        heappush(self.R, v - self.add_r)

    def add_a_minus_x(self, a):
        R = self.R
        if R:
            r0 = R[0] + self.add_r
            if a > r0:
                self.min_f += a - r0
        v = heappushpop(R, a - self.add_r) + self.add_r
        heappush(self.L, -(v - self.add_l))

    def add_abs(self, a):
        self.add_x_minus_a(a)
        self.add_a_minus_x(a)

    def clear_right(self):
        self.R = []

    def clear_left(self):
        self.L = []

    def shift(self, a, b=None):
        if b is None:
            b = a
        self.add_l += a
        self.add_r += b

    def eval(self, x):
        res = self.min_f
        add_l = self.add_l
        add_r = self.add_r
        for v in self.L:
            l = -v + add_l
            if l > x:
                res += l - x
        for v in self.R:
            r = v + add_r
            if x > r:
                res += x - r
        return res
