class BinaryTrie:
    """
    Binary Trie（非負整数の多重集合）
    0 以上 2**bit_len 未満の整数を管理する。各操作 O(bit_len)
    xor をかけた状態での最小・最大・k番目が取れるのが強み。

    bt = BinaryTrie(bit_len=30)
    bt.add(x)                   # x を1個追加（add(x, c) で c 個）
    bt.discard(x)               # x を1個削除（discard(x, c) で最大 c 個）。1個でも消せたら True
    bt.count(x)                 # x の個数
    len(bt)                     # 要素数
    bt.kth(k, xor=0)            # {v ^ xor} の中で k 番目(0-indexed)に小さい値
    bt.min_xor(x)               # min(v ^ x)
    bt.max_xor(x)               # max(v ^ x)
    bt.count_less(x, xor=0)     # v ^ xor < x となる v の個数

    「全要素に xor をかける」操作は、外で累積 xor を持って各クエリの xor 引数に渡す。

    使用例:
    Library-Checker Set Xor-Min https://judge.yosupo.jp/submission/422286
    Binary_Trieが持つ2要素のXor-Min ノードを追加し、追加のたびに通ってきたパスのノードを更新
    ABC308-G Minumum Xor Pair Query https://atcoder.jp/contests/abc308/submissions/81373348
    """

    def __init__(self, bit_len=30):
        self.B = bit_len
        # ノード 0 は「存在しない」を表す番兵（個数 0、子も 0）、ノード 1 が根
        # ノード k の子は ch[2k], ch[2k+1]
        self.ch = [0, 0, 0, 0]
        self.cnt = [0, 0]

    def __len__(self):
        return self.cnt[1]

    def add(self, x, c=1):
        ch = self.ch
        cnt = self.cnt
        k = 1
        cnt[1] += c
        for i in range(self.B - 1, -1, -1):
            j = 2 * k + ((x >> i) & 1)
            nx = ch[j]
            if not nx:
                nx = ch[j] = len(cnt)
                ch.append(0)
                ch.append(0)
                cnt.append(0)
            k = nx
            cnt[k] += c

    def count(self, x):
        ch = self.ch
        k = 1
        for i in range(self.B - 1, -1, -1):
            k = ch[2 * k + ((x >> i) & 1)]
        return self.cnt[k]

    def discard(self, x, c=1):
        have = self.count(x)
        if c > have:
            c = have
        if c <= 0:
            return False
        self.add(x, -c)
        return True

    def kth(self, k, xor=0):
        ch = self.ch
        cnt = self.cnt
        if not 0 <= k < cnt[1]:
            raise IndexError
        v = 1
        res = 0
        for i in range(self.B - 1, -1, -1):
            b = (xor >> i) & 1
            c = ch[2 * v + b]
            if k < cnt[c]:
                v = c
            else:
                k -= cnt[c]
                v = ch[2 * v + (b ^ 1)]
                res |= 1 << i
        return res

    def min_xor(self, x):
        return self.kth(0, x)

    def max_xor(self, x):
        return self.kth(self.cnt[1] - 1, x)

    def count_less(self, x, xor=0):
        if x <= 0:
            return 0
        if x >= 1 << self.B:
            return self.cnt[1]
        ch = self.ch
        cnt = self.cnt
        v = 1
        res = 0
        for i in range(self.B - 1, -1, -1):
            b = (xor >> i) & 1
            if (x >> i) & 1:
                res += cnt[ch[2 * v + b]]
                v = ch[2 * v + (b ^ 1)]
            else:
                v = ch[2 * v + b]
        return res
