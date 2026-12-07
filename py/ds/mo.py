class Mo:
    """
    Mo's algorithm（クエリ平方分割）
    区間クエリ [l, r) を先読みして並べ替え、区間の端を1つずつ伸縮させて全部に答える。
    伸縮1回が O(α) のとき全体 O(α N √Q)

    mo = Mo(n)
    mo.add(l, r)                 # クエリ [l, r) を追加（追加順に 0, 1, 2, ... と番号が付く）
    mo.run(add, erase, out)      # add(i): a[i] を区間に入れる / erase(i): a[i] を区間から出す
                                 # out(q): クエリ q の答えを記録する
    mo.run(add_left, add_right, erase_left, erase_right, out)   # 左右で処理が違うとき

    PyPy では関数呼び出しが遅いので、TLE するときは mo.order() で処理順だけ受け取り、
    while ループの中に add / erase の中身を直接書く:

        l = r = 0
        for q in mo.order():
            ql = mo.ls[q]; qr = mo.rs[q]
            while l > ql: l -= 1; (a[l] を追加)
            while r < qr: (a[r] を追加); r += 1
            while l < ql: (a[l] を削除); l += 1
            while r > qr: r -= 1; (a[r] を削除)
            ans[q] = ...

    使用例:
    """

    def __init__(self, n):
        self.n = n
        self.ls = []
        self.rs = []

    def add(self, l, r):
        self.ls.append(l)
        self.rs.append(r)

    def order(self):
        """クエリ番号を処理順に並べたリストを返す"""
        n = self.n
        ls = self.ls
        rs = self.rs
        q = len(ls)
        if q == 0:
            return []
        bs = max(1, int(n / max(1.0, q ** 0.5)))
        m = n + 1
        key = [0] * q
        for i in range(q):
            b = ls[i] // bs
            # 偶数ブロックは r の昇順、奇数ブロックは r の降順
            key[i] = b * m + (n - rs[i] if b & 1 else rs[i])
        return sorted(range(q), key=key.__getitem__)

    def run(self, add_left, add_right, erase_left=None, erase_right=None, out=None):
        if erase_right is None:
            # run(add, erase, out) の形
            add_left, add_right, erase_left, erase_right, out = add_left, add_left, add_right, add_right, erase_left
        ls = self.ls
        rs = self.rs
        l = r = 0
        for q in self.order():
            ql = ls[q]
            qr = rs[q]
            while l > ql:
                l -= 1
                add_left(l)
            while r < qr:
                add_right(r)
                r += 1
            while l < ql:
                erase_left(l)
                l += 1
            while r > qr:
                r -= 1
                erase_right(r)
            out(q)
