class MeldableHeap:
    """
    マージ可能ヒープ（Skew Heap・配列ベース・非再帰・全体加算つき）
    最小値を取り出せるヒープどうしを、ならし O(log N) で併合できる。
    1つのインスタンスの中に複数のヒープを持ち、各ヒープは「根のノード番号」（空なら -1）で表す。
    ヒープを変更する操作は新しい根を返すので、必ず受け取ること。

    h = MeldableHeap()
    r = -1                      # 空のヒープ
    r = h.push(r, x)            # x を追加
    h.top(r)                    # 最小値（空ならエラー）
    r = h.pop(r)                # 最小値を削除
    r = h.meld(r1, r2)          # 2つのヒープを併合（r1, r2 は以後使えない）
    h.add(r, v)                 # ヒープ r の全要素に v を加算  O(1)
    h.empty(r)                  # 空か
    h.items(r)                  # 全要素のリスト（順不同）  O(サイズ)。デバッグ用

    最大値が欲しいときは符号を反転して入れる。
    値に付随する情報を持たせたいときは push の戻り値と同時に増える「ノード番号 = h.size() - 1」を
    添字にして別配列で管理するか、値 * (大きな定数) + 番号 のように1整数に詰める
    （add を使うなら前者）。

    典型: 木の部分木ごとのヒープを親に併合していく（マージテクより log が1つ軽い）、最小有向全域木。

    使用例:
    """

    def __init__(self):
        self.key = []   # ノードの値（自分への遅延は反映済み）
        self.left = []
        self.right = []
        self.lazy = []  # 子孫にまだ伝えていない加算値

    def size(self):
        """これまでに作ったノードの総数"""
        return len(self.key)

    def empty(self, r):
        return r == -1

    def top(self, r):
        if r == -1:
            raise IndexError("top from empty heap")
        return self.key[r]

    def add(self, r, v):
        if r != -1:
            self.key[r] += v
            self.lazy[r] += v

    def _push_down(self, a):
        lz = self.lazy[a]
        if lz:
            key = self.key
            lazy = self.lazy
            c = self.left[a]
            if c != -1:
                key[c] += lz
                lazy[c] += lz
            c = self.right[a]
            if c != -1:
                key[c] += lz
                lazy[c] += lz
            lazy[a] = 0

    def meld(self, a, b):
        if a == -1:
            return b
        if b == -1:
            return a
        key = self.key
        left = self.left
        right = self.right
        if key[a] > key[b]:
            a, b = b, a
        root = a
        # a の右の子と b を併合したものを a の左の子にし、元の左の子を右に回す（これを下へ繰り返す）
        while True:
            self._push_down(a)
            r = right[a]
            right[a] = left[a]
            if r == -1:
                left[a] = b
                break
            if key[r] > key[b]:
                r, b = b, r
            left[a] = r
            a = r
        return root

    def push(self, r, x):
        v = len(self.key)
        self.key.append(x)
        self.left.append(-1)
        self.right.append(-1)
        self.lazy.append(0)
        return self.meld(r, v)

    def pop(self, r):
        if r == -1:
            raise IndexError("pop from empty heap")
        self._push_down(r)
        return self.meld(self.left[r], self.right[r])

    def items(self, r):
        res = []
        if r == -1:
            return res
        # 遅延を足しながら降りる（構造は変えない）
        stack = [(r, 0)]
        key = self.key
        while stack:
            v, acc = stack.pop()
            res.append(key[v] + acc)
            acc += self.lazy[v]
            if self.left[v] != -1:
                stack.append((self.left[v], acc))
            if self.right[v] != -1:
                stack.append((self.right[v], acc))
        return res
