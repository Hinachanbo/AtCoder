from bisect import bisect_right


class PartiallyPersistentUnionFind:
    """
    部分永続 Union-Find
    「t 回目の merge が終わった時点」の連結性を後から質問できる（更新は最新版にのみ可能）。
    merge / leader / same / size が O(log N)、first_same が O(log^2 N)

    時刻の定義: 初期状態が時刻 0。merge を1回呼ぶたびに時刻が 1 進む（何も繋がらなくても進む）。
                つまり時刻 t = 「最初の t 回の merge を行った状態」。現在時刻は uf.now。

    uf = PartiallyPersistentUnionFind(n)
    uf.merge(a, b)           # 併合して時刻を進める。新たに繋がったら True
    uf.leader(a, t)          # 時刻 t での代表元（t 省略時は現在）
    uf.same(a, b, t)         # 時刻 t で同じ連結成分か
    uf.size(a, t)            # 時刻 t での a の連結成分のサイズ
    uf.first_same(a, b)      # a と b が初めて連結になる時刻（最後まで非連結なら None）

    使用例:
    """

    def __init__(self, n):
        self.n = n
        self.now = 0
        self.par = [-1] * n
        # last[v]: v が根でなくなった時刻（根のままなら INF）
        self.INF = 1 << 60
        self.last = [self.INF] * n
        # 根 v のサイズの変化の記録: 時刻 times[v][i] 以降のサイズが sizes[v][i]
        self.times = [[0] for _ in range(n)]
        self.sizes = [[1] for _ in range(n)]

    def leader(self, a, t=None):
        if t is None:
            t = self.now
        last = self.last
        par = self.par
        while last[a] <= t:
            a = par[a]
        return a

    def merge(self, a, b):
        self.now += 1
        t = self.now
        par = self.par
        while par[a] >= 0:
            a = par[a]
        while par[b] >= 0:
            b = par[b]
        if a == b:
            return False
        if par[a] > par[b]:
            a, b = b, a
        par[a] += par[b]
        par[b] = a
        self.last[b] = t
        self.times[a].append(t)
        self.sizes[a].append(-par[a])
        return True

    def same(self, a, b, t=None):
        return self.leader(a, t) == self.leader(b, t)

    def size(self, a, t=None):
        if t is None:
            t = self.now
        a = self.leader(a, t)
        return self.sizes[a][bisect_right(self.times[a], t) - 1]

    def first_same(self, a, b):
        if not self.same(a, b):
            return None
        # same(a, b, ng) が False、same(a, b, ok) が True
        ng = -1
        ok = self.now
        while ok - ng > 1:
            mid = (ok + ng) >> 1
            if self.same(a, b, mid):
                ok = mid
            else:
                ng = mid
        return ok
