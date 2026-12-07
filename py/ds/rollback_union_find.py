class RollbackUnionFind:
    """
    undo 付き Union-Find（経路圧縮なし・union by size）
    merge / leader / same / size が O(log N)、undo が O(1)

    uf = RollbackUnionFind(n)
    uf.merge(a, b)       # 併合。新たに繋がったら True
    uf.same(a, b) / uf.leader(a) / uf.size(a) / uf.count
    uf.undo()            # 直前の merge 1回を取り消す（何も繋がらなかった merge も1回と数える）
    s = uf.snapshot()    # 現在の状態を覚える
    uf.rollback(s)       # snapshot() した時点まで戻す

    使用例:
    """

    def __init__(self, n):
        self.n = n
        self.count = n
        self.par = [-1] * n
        # merge 1回につき (a, par[a], b, par[b]) を積む
        self.hist = []

    def leader(self, a):
        par = self.par
        while par[a] >= 0:
            a = par[a]
        return a

    def merge(self, a, b):
        par = self.par
        while par[a] >= 0:
            a = par[a]
        while par[b] >= 0:
            b = par[b]
        hist = self.hist
        if par[a] > par[b]:
            a, b = b, a
        hist.append(a)
        hist.append(par[a])
        hist.append(b)
        hist.append(par[b])
        if a == b:
            return False
        par[a] += par[b]
        par[b] = a
        self.count -= 1
        return True

    def same(self, a, b):
        return self.leader(a) == self.leader(b)

    def size(self, a):
        return -self.par[self.leader(a)]

    def undo(self):
        hist = self.hist
        par = self.par
        pb = hist.pop()
        b = hist.pop()
        pa = hist.pop()
        a = hist.pop()
        par[a] = pa
        par[b] = pb
        if a != b:
            self.count += 1

    def snapshot(self):
        return len(self.hist)

    def rollback(self, state=0):
        while len(self.hist) > state:
            self.undo()


class OfflineDynamicConnectivity:
    """
    オフライン動的連結性（辺の追加・削除がある無向グラフの連結性クエリをまとめて処理）
    クエリ列を時間軸のセグメント木に載せ、Rollback Union-Find で DFS する。
    O((N + Q) log Q log N)

    odc = OfflineDynamicConnectivity(n)
    入力を読みながら、時系列順に次を呼ぶ:
      odc.add_edge(u, v)       # 辺を追加（多重辺可）
      odc.remove_edge(u, v)    # 辺を1本削除（存在すること）
      i = odc.query()          # 「今の状態について質問する」時点を登録。質問番号 i（0, 1, 2, ...）を返す
    最後に
      odc.run(f)               # 質問番号 i の時点のグラフを表す uf を用意して f(uf, i) を i の昇順に呼ぶ
    f の中では uf.same(a, b), uf.size(a), uf.count などを使って答えを計算する
    （f の中で uf.merge してもよいが、必ず uf.undo / rollback で元に戻すこと）。

    例:
      ans = [None] * q
      qs = []
      for 各クエリ:
          種類1: odc.add_edge(u, v)
          種類2: odc.remove_edge(u, v)
          種類3: odc.query(); qs.append((a, b))
      def f(uf, i):
          a, b = qs[i]
          ans[i] = uf.same(a, b)
      odc.run(f)
    """

    def __init__(self, n):
        self.n = n
        self.q = 0
        # 辺 (u, v) -> 追加された時刻のスタック
        self.open = {}
        # (u, v, 開始時刻, 終了時刻)
        self.segs = []

    def add_edge(self, u, v):
        if u > v:
            u, v = v, u
        key = u * self.n + v
        if key in self.open:
            self.open[key].append(self.q)
        else:
            self.open[key] = [self.q]

    def remove_edge(self, u, v):
        if u > v:
            u, v = v, u
        l = self.open[u * self.n + v].pop()
        if l < self.q:
            self.segs.append((u, v, l, self.q))

    def query(self):
        self.q += 1
        return self.q - 1

    def run(self, f):
        q = self.q
        n = self.n
        uf = RollbackUnionFind(n)
        if q == 0:
            return uf
        segs = list(self.segs)
        for key, st in self.open.items():
            u, v = divmod(key, n)
            for l in st:
                if l < q:
                    segs.append((u, v, l, q))
        size = 1
        while size < q:
            size *= 2
        eu = [None] * (2 * size)
        ev = [None] * (2 * size)
        for u, v, l, r in segs:
            l += size
            r += size
            while l < r:
                if l & 1:
                    if eu[l] is None:
                        eu[l] = []
                        ev[l] = []
                    eu[l].append(u)
                    ev[l].append(v)
                    l += 1
                if r & 1:
                    r -= 1
                    if eu[r] is None:
                        eu[r] = []
                        ev[r] = []
                    eu[r].append(u)
                    ev[r].append(v)
                l >>= 1
                r >>= 1
        saved = [0] * (2 * size)
        merge = uf.merge
        stack = [1]
        while stack:
            k = stack.pop()
            if k < 0:
                uf.rollback(saved[~k])
                continue
            saved[k] = uf.snapshot()
            if eu[k] is not None:
                us = eu[k]
                vs = ev[k]
                for i in range(len(us)):
                    merge(us[i], vs[i])
            if k >= size:
                if k - size < q:
                    f(uf, k - size)
                uf.rollback(saved[k])
            else:
                stack.append(~k)
                stack.append(2 * k + 1)
                stack.append(2 * k)
        return uf
