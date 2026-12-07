class SWAG:
    """
    Sliding Window Aggregation（キューに入っている要素全体の積を O(1) で求める）
    末尾に追加・先頭から削除・全体の積 がならし O(1)
    op は結合則を満たせばよい（逆元不要・可換でなくてよい）。尺取り法と相性が良い。

    q = SWAG(op, e)
    q.push(x)        # 末尾に追加
    q.pop()          # 先頭を削除（値は返さない）
    q.prod()         # op(先頭, ..., 末尾)。空なら e
    len(q)

    例: 区間 gcd の尺取り  SWAG(math.gcd, 0)

    使用例:
    """

    def __init__(self, op, e):
        self.op = op
        self.e = e
        # 先頭側: fagg[-1] = 先頭側に入っている要素全体の積。pop するたびに末尾を1つ捨てる
        self.fagg = []
        self.back = []   # 末尾側の生の値
        self.bagg = e    # back に入っている要素全体の積

    def __len__(self):
        return len(self.fagg) + len(self.back)

    def push(self, x):
        self.back.append(x)
        self.bagg = self.op(self.bagg, x)

    def pop(self):
        fagg = self.fagg
        if not fagg:
            # back の中身を逆順に front へ移す
            op = self.op
            back = self.back
            s = self.e
            while back:
                s = op(back.pop(), s)
                fagg.append(s)
            self.bagg = self.e
        fagg.pop()

    def prod(self):
        if self.fagg:
            return self.op(self.fagg[-1], self.bagg)
        return self.bagg


def sliding_window_min(a, k, is_min=True):
    """
    スライド最小値（最大値）  O(N)
    長さ k の各窓 a[i..i+k) の最小値を並べたリスト（長さ N-k+1）を返す。
    is_min=False で最大値。
    """
    n = len(a)
    if k <= 0 or k > n:
        return []
    if not is_min:
        return [-v for v in sliding_window_min([-v for v in a], k)]
    # dq[head:] が単調増加になるように添字を持つ
    dq = [0] * n
    head = 0
    tail = 0
    res = [0] * (n - k + 1)
    for i in range(n):
        v = a[i]
        while tail > head and a[dq[tail - 1]] >= v:
            tail -= 1
        dq[tail] = i
        tail += 1
        if dq[head] <= i - k:
            head += 1
        if i >= k - 1:
            res[i - k + 1] = a[dq[head]]
    return res
