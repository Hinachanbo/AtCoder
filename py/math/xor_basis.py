class XorBasis:
    """
    XOR 基底（F2 上の掃き出し法）
    整数の集合から「いくつか選んで xor して作れる値」の全体を管理する。
    追加・判定・最大/最小 は O(log A)（A は値の上限）

    xb = XorBasis()              # または XorBasis(iterable)
    xb.add(x)                    # x を追加。基底が増えたら（= 既存の値から作れなかったら）True
    xb.contains(x)               # x を作れるか（0 は常に作れる）
    xb.rank                      # 基底の本数。作れる値は 2^rank 種類
    xb.max_xor(x=0)              # x ^ (作れる値) の最大値
    xb.min_xor(x=0)              # x ^ (作れる値) の最小値
    xb.kth(k)                    # 作れる値のうち小さい方から k 番目（0-indexed、0 <= k < 2^rank）
    xb.basis                     # 基底（最上位ビットが相異なる）
    xb.merge(other)              # 別の基底を併合

    N 個の数から作れる値 v について、v を作る選び方は 2^(N - rank) 通り。

    使用例:
    グラフを「全域木」と「閉路」に分解する
    ① BFS で全域木を作り、頂点1から各頂点への木上のパスの XOR A_v を求める
    ② 木に含まれない辺 (u, v, w) がつくる閉路の XOR (A_u ^ A_v ^ w) を XorBasis に入れる
       （辺は往復すれば打ち消し合うので、どの閉路も好きなだけ XOR できる）
    ③ B_v = min_xor(A_v) で正規化する
       f(x) = min_xor(x) は f(x ^ y) = f(x) ^ f(y) を満たすので、
       u-v 間の最小値 f(A_u ^ A_v) は B_u ^ B_v になる
    ④ B_i ^ B_j <= K を満たす組 (i < j) の個数を BinaryTrie で数える
       count_less(K + 1, B_v) で数えてから add(B_v) する (各組を1回ずつ数える) 
    ABC451 G - Minimum XOR Walk https://atcoder.jp/contests/abc451/submissions/81374016
    """

    def __init__(self, a=()):
        self.basis = []
        self._reduced = None
        for x in a:
            self.add(x)

    @property
    def rank(self):
        return len(self.basis)

    def add(self, x):
        for b in self.basis:
            if x ^ b < x:
                x ^= b
        if x:
            self.basis.append(x)
            self._reduced = None
            return True
        return False

    def contains(self, x):
        for b in self.basis:
            if x ^ b < x:
                x ^= b
        return x == 0

    def min_xor(self, x=0):
        for b in self.basis:
            if x ^ b < x:
                x ^= b
        return x

    def max_xor(self, x=0):
        # 最上位ビットの大きい基底から貪欲に
        for b in sorted(self.basis, reverse=True):
            if x ^ b > x:
                x ^= b
        return x

    def _reduce(self):
        # 簡約化: 各基底の最上位ビットが他の基底では 0 になるようにする（昇順で保持）
        bs = sorted(self.basis, reverse=True)
        n = len(bs)
        for i in range(n):
            top = 1 << (bs[i].bit_length() - 1)
            for j in range(i):
                if bs[j] & top:
                    bs[j] ^= bs[i]
        bs.reverse()
        self._reduced = bs
        return bs

    def kth(self, k):
        bs = self._reduced
        if bs is None:
            bs = self._reduce()
        res = 0
        i = 0
        while k:
            if k & 1:
                res ^= bs[i]
            k >>= 1
            i += 1
        return res

    def merge(self, other):
        for b in other.basis:
            self.add(b)
