class Doubling:
    """
    ダブリング  構築 O(N log K)、クエリ O(log K)
    各頂点から行き先が1つ決まっているとき、k 歩先を高速に求める。

    to[v]  : v の 1 歩先
    max_k  : クエリで与える k の最大値
    weight : （省略可）weight[v] = v から 1 歩進むときに得る値
    op, e  : weight を合成する演算と単位元（既定は和）。結合則を満たせばよい

    db = Doubling(to, max_k)
    db.jump(v, k)                 # v から k 歩先の頂点
    db = Doubling(to, max_k, weight)
    db.jump_prod(v, k)            # (k 歩先の頂点, 道中の weight の合成)
                                  #   = (.., op(weight[v], weight[to[v]], ...) を k 個分)
    db.max_jump(v, ok)            # ok(k 歩先の頂点) が True となる最大の k と、その頂点
                                  #   ok は「進むほど False になる」単調性が必要。ok(v) は True であること
                                  #   答えは 2^(max_k のビット長) - 1 以下の範囲で探す

    行き先が無い頂点（根など）は to[v] = v としておくとよい。

    使用例:
    ABC488 D - Moving Rooms https://atcoder.jp/contests/abc488/submissions/81446365
    """

    def __init__(self, to, max_k, weight=None, op=None, e=0):
        n = len(to)
        self.n = n
        log = max(1, max_k.bit_length())
        self.log = log
        table = [list(to)]
        for _ in range(log - 1):
            prev = table[-1]
            table.append([prev[prev[v]] for v in range(n)])
        self.table = table
        self.e = e
        if op is None:
            op = lambda a, b: a + b
        self.op = op
        if weight is None:
            self.wtable = None
        else:
            wtable = [list(weight)]
            for i in range(log - 1):
                prev = table[i]
                pw = wtable[-1]
                wtable.append([op(pw[v], pw[prev[v]]) for v in range(n)])
            self.wtable = wtable

    def jump(self, v, k):
        table = self.table
        i = 0
        while k:
            if k & 1:
                v = table[i][v]
            k >>= 1
            i += 1
        return v

    def jump_prod(self, v, k):
        table = self.table
        wtable = self.wtable
        op = self.op
        res = self.e
        i = 0
        while k:
            if k & 1:
                res = op(res, wtable[i][v])
                v = table[i][v]
            k >>= 1
            i += 1
        return v, res

    def max_jump(self, v, ok):
        table = self.table
        k = 0
        for i in range(self.log - 1, -1, -1):
            nv = table[i][v]
            if ok(nv):
                v = nv
                k += 1 << i
        return k, v
